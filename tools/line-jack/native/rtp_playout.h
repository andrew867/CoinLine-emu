// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <map>

namespace coinline::line_jack {

inline constexpr std::size_t pcm_frame_samples = 160;
using pcm_frame = std::array<std::int16_t, pcm_frame_samples>;

enum class packet_result {
	accepted,
	duplicate,
	late,
	invalid_timestamp,
	overflow,
};

enum class playout_state {
	waiting,
	audio,
	concealment,
	starved,
};

struct playout_result {
	playout_state state = playout_state::waiting;
	pcm_frame samples{};
	std::uint16_t sequence = 0;
	std::uint32_t timestamp = 0;
};

struct playout_telemetry {
	std::uint64_t accepted = 0;
	std::uint64_t duplicate = 0;
	std::uint64_t late = 0;
	std::uint64_t invalid_timestamp = 0;
	std::uint64_t overflow = 0;
	std::uint64_t audio = 0;
	std::uint64_t concealed = 0;
	std::uint64_t starvation = 0;
	std::uint64_t talkspurt_reanchors = 0;
	std::size_t maximum_depth = 0;
};

// A bounded PCMU playout queue. Sequence numbers determine ordering and RTP
// timestamps prove each 20 ms slot. Silence is returned only for a missing RTP
// slot after playout has started; a bounded run of missing slots forces a fresh
// prime instead of concealing an unbounded transport failure.
class rtp_playout {
public:
	explicit rtp_playout(std::size_t prime_packets = 1, std::size_t maximum_packets = 32,
		std::size_t starvation_packets = 3);

	packet_result push(std::uint16_t sequence, std::uint32_t timestamp, pcm_frame const &samples,
		bool marker = false);
	playout_result tick(bool advance_missing = true);
	void reset();

	bool started() const noexcept { return m_started; }
	std::size_t depth() const noexcept { return m_frames.size(); }
	playout_telemetry const &telemetry() const noexcept { return m_telemetry; }

private:
	struct frame_entry {
		std::uint16_t sequence = 0;
		std::uint32_t timestamp = 0;
		pcm_frame samples{};
	};

	std::int64_t extend_sequence(std::uint16_t sequence) const noexcept;
	bool prime_ready() const noexcept;

	std::size_t const m_prime_packets;
	std::size_t const m_maximum_packets;
	std::size_t const m_starvation_packets;
	std::map<std::int64_t, frame_entry> m_frames;
	bool m_have_anchor = false;
	std::int64_t m_anchor_sequence = 0;
	std::uint32_t m_anchor_timestamp = 0;
	std::int64_t m_highest_sequence = 0;
	std::int64_t m_expected_sequence = 0;
	bool m_started = false;
	std::size_t m_missing_slots = 0;
	playout_telemetry m_telemetry;
};

} // namespace coinline::line_jack
