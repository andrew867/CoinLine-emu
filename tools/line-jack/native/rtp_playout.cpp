// SPDX-License-Identifier: GPL-2.0-or-later
#include "rtp_playout.h"

#include <algorithm>
#include <stdexcept>

namespace coinline::line_jack {

rtp_playout::rtp_playout(std::size_t prime_packets, std::size_t maximum_packets,
		std::size_t starvation_packets)
	: m_prime_packets(prime_packets)
	, m_maximum_packets(maximum_packets)
	, m_starvation_packets(starvation_packets)
{
	if (!m_prime_packets || m_prime_packets > m_maximum_packets || m_starvation_packets < 2)
		throw std::invalid_argument("invalid RTP playout bounds");
}

std::int64_t rtp_playout::extend_sequence(std::uint16_t sequence) const noexcept
{
	if (!m_have_anchor)
		return sequence;
	auto const reference = static_cast<std::uint16_t>(m_highest_sequence);
	auto const delta = static_cast<std::int16_t>(sequence - reference);
	return m_highest_sequence + delta;
}

packet_result rtp_playout::push(std::uint16_t sequence, std::uint32_t timestamp,
		pcm_frame const &samples, bool marker)
{
	auto extended = extend_sequence(sequence);
	if (m_have_anchor && marker && m_frames.empty()
			&& extended > m_highest_sequence) {
		auto const expected = m_anchor_timestamp
			+ static_cast<std::uint32_t>((extended - m_anchor_sequence) * pcm_frame_samples);
		// RFC 3551 section 4.1 permits a marked talkspurt after suppressed
		// silence. Re-anchor only once the previous burst has drained; never
		// discard queued audio or excuse a discontinuity inside a burst.
		if (static_cast<std::int32_t>(timestamp - expected) > 0) {
			reset();
			++m_telemetry.talkspurt_reanchors;
			extended = sequence;
		}
	}
	if (!m_have_anchor) {
		m_have_anchor = true;
		m_anchor_sequence = extended;
		m_anchor_timestamp = timestamp;
		m_highest_sequence = extended;
	}
	auto const expected_timestamp = m_anchor_timestamp
		+ static_cast<std::uint32_t>((extended - m_anchor_sequence) * pcm_frame_samples);
	if (timestamp != expected_timestamp) {
		++m_telemetry.invalid_timestamp;
		return packet_result::invalid_timestamp;
	}
	if (m_started && extended < m_expected_sequence) {
		++m_telemetry.late;
		return packet_result::late;
	}
	if (m_frames.contains(extended)) {
		++m_telemetry.duplicate;
		return packet_result::duplicate;
	}
	if (m_frames.size() >= m_maximum_packets) {
		++m_telemetry.overflow;
		return packet_result::overflow;
	}
	m_frames.emplace(extended, frame_entry{sequence, timestamp, samples});
	m_highest_sequence = std::max(m_highest_sequence, extended);
	++m_telemetry.accepted;
	m_telemetry.maximum_depth = std::max(m_telemetry.maximum_depth, m_frames.size());
	return packet_result::accepted;
}

bool rtp_playout::prime_ready() const noexcept
{
	if (m_frames.size() < m_prime_packets)
		return false;
	auto sequence = m_frames.begin()->first;
	for (std::size_t index = 0; index < m_prime_packets; ++index, ++sequence)
		if (!m_frames.contains(sequence))
			return false;
	return true;
}

playout_result rtp_playout::tick(bool advance_missing)
{
	if (!m_started) {
		if (!prime_ready())
			return {};
		m_expected_sequence = m_frames.begin()->first;
		m_missing_slots = 0;
		m_started = true;
	}

	playout_result result;
	result.sequence = static_cast<std::uint16_t>(m_expected_sequence);
	result.timestamp = m_anchor_timestamp
		+ static_cast<std::uint32_t>((m_expected_sequence - m_anchor_sequence) * pcm_frame_samples);
	if (auto const found = m_frames.find(m_expected_sequence); found != m_frames.end()) {
		result.state = playout_state::audio;
		result.sequence = found->second.sequence;
		result.timestamp = found->second.timestamp;
		result.samples = found->second.samples;
		m_frames.erase(found);
		m_missing_slots = 0;
		++m_expected_sequence;
		++m_telemetry.audio;
		return result;
	}
	if (!advance_missing)
		return {};

	++m_missing_slots;
	++m_expected_sequence;
	if (m_missing_slots >= m_starvation_packets) {
		result.state = playout_state::starved;
		m_started = false;
		m_missing_slots = 0;
		m_frames.clear();
		++m_telemetry.starvation;
		return result;
	}
	result.state = playout_state::concealment;
	++m_telemetry.concealed;
	return result;
}

void rtp_playout::reset()
{
	m_frames.clear();
	m_have_anchor = false;
	m_anchor_sequence = 0;
	m_anchor_timestamp = 0;
	m_highest_sequence = 0;
	m_expected_sequence = 0;
	m_started = false;
	m_missing_slots = 0;
}

} // namespace coinline::line_jack
