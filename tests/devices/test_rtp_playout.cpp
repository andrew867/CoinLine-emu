// SPDX-License-Identifier: GPL-2.0-or-later
#include "rtp_playout.h"

#include <cstdint>
#include <iostream>

using namespace coinline::line_jack;

namespace {

int fail(char const *message)
{
	std::cerr << "FAIL: " << message << '\n';
	return 1;
}

pcm_frame frame(std::int16_t value)
{
	pcm_frame result;
	result.fill(value);
	return result;
}

} // namespace

int main()
{
	rtp_playout queue(3, 6, 3);
	if (queue.push(101, 1160, frame(101)) != packet_result::accepted)
		return fail("first reordered packet was rejected");
	if (queue.push(100, 1000, frame(100)) != packet_result::accepted)
		return fail("earlier reordered packet was rejected");
	if (queue.tick().state != playout_state::waiting)
		return fail("startup did not wait for its full contiguous prime");
	if (queue.push(102, 1320, frame(102)) != packet_result::accepted)
		return fail("startup tail packet was rejected");
	for (std::uint16_t sequence = 100; sequence != 103; ++sequence) {
		auto const out = queue.tick();
		if (out.state != playout_state::audio || out.sequence != sequence
				|| out.timestamp != 1000U + (sequence - 100U) * 160U
				|| out.samples.front() != static_cast<std::int16_t>(sequence))
			return fail("startup playout changed sequence, timestamp, or samples");
	}
	if (queue.push(102, 1320, frame(2)) != packet_result::late)
		return fail("late packet was not rejected");
	if (queue.push(103, 1480, frame(103)) != packet_result::accepted
			|| queue.push(103, 1480, frame(3)) != packet_result::duplicate)
		return fail("duplicate packet was not rejected");
	if (queue.push(104, 1481, frame(4)) != packet_result::invalid_timestamp)
		return fail("timestamp discontinuity was not rejected");
	if (queue.push(105, 1800, frame(105)) != packet_result::accepted
			|| queue.push(104, 1640, frame(104)) != packet_result::accepted)
		return fail("bounded packet reorder was not accepted");
	for (std::uint16_t sequence = 103; sequence != 106; ++sequence) {
		auto const out = queue.tick();
		if (out.state != playout_state::audio || out.sequence != sequence)
			return fail("reordered playout changed packet order");
	}

	auto first_missing = queue.tick();
	auto second_missing = queue.tick();
	auto starved = queue.tick();
	if (first_missing.state != playout_state::concealment || first_missing.sequence != 106
			|| second_missing.state != playout_state::concealment || second_missing.sequence != 107
			|| starved.state != playout_state::starved || starved.sequence != 108)
		return fail("missing RTP slots did not conceal for a bounded interval then starve");
	if (queue.started() || queue.depth())
		return fail("starvation did not clear stale playout state");
	for (std::uint16_t sequence = 109; sequence != 112; ++sequence)
		if (queue.push(sequence, 1000U + (sequence - 100U) * 160U, frame(sequence)) != packet_result::accepted)
			return fail("post-starvation re-prime packet was rejected");
	if (queue.tick().sequence != 109 || !queue.started())
		return fail("post-starvation playout did not re-prime");

	rtp_playout bounded(1, 2, 2);
	if (bounded.push(7, 900, frame(7)) != packet_result::accepted
			|| bounded.push(8, 1060, frame(8)) != packet_result::accepted
			|| bounded.push(9, 1220, frame(9)) != packet_result::overflow
			|| bounded.depth() != 2)
		return fail("jitter queue did not enforce its packet bound");

	auto const &telemetry = queue.telemetry();
	if (telemetry.accepted != 9 || telemetry.duplicate != 1 || telemetry.late != 1
			|| telemetry.invalid_timestamp != 1 || telemetry.audio != 7
			|| telemetry.concealed != 2 || telemetry.starvation != 1
			|| telemetry.maximum_depth != 3)
		return fail("playout telemetry did not match observed outcomes");

	rtp_playout bursts(1, 6, 3);
	if (bursts.push(35466, 1760, frame(1)) != packet_result::accepted
			|| bursts.tick().state != playout_state::audio)
		return fail("initial talkspurt did not play");
	for (int index = 0; index < 3; ++index) bursts.tick();
	if (bursts.push(35467, 4640, frame(2)) != packet_result::invalid_timestamp)
		return fail("unmarked timestamp jump was accepted");
	if (bursts.push(35467, 4640, frame(2), true) != packet_result::accepted
			|| bursts.push(35468, 4800, frame(3)) != packet_result::accepted)
		return fail("marked talkspurt after suppressed silence was rejected");
	if (bursts.tick().samples.front() != 2 || bursts.tick().samples.front() != 3
			|| bursts.telemetry().talkspurt_reanchors != 1)
		return fail("talkspurt restart changed audio or lost its evidence");
	if (bursts.push(35469, 4960, frame(4)) != packet_result::accepted)
		return fail("talkspurt continuation was rejected");
	if (bursts.push(35470, 9000, frame(5), true) != packet_result::invalid_timestamp)
		return fail("marker discarded queued active audio");
	if (bursts.tick(false).samples.front() != 4
			|| bursts.tick(false).state != playout_state::waiting
			|| bursts.telemetry().concealed != 2)
		return fail("packet-driven drain invented silence without a proven sequence hole");
	if (bursts.push(35470, 9000, frame(5), true) != packet_result::accepted
			|| bursts.tick(false).samples.front() != 5)
		return fail("drained packet-driven stream rejected the next marked talkspurt");

	std::cout << "RTP playout sequence, timestamp, jitter, starvation, and bounds verified\n";
	return 0;
}
