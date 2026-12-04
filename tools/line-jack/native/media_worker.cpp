// SPDX-License-Identifier: GPL-2.0-or-later
#include "rtp_playout.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <iomanip>
#include <iostream>
#include <limits>
#include <mutex>
#include <optional>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#include <avrt.h>
using socket_handle = SOCKET;
constexpr socket_handle invalid_socket_handle = INVALID_SOCKET;
#else
#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <unistd.h>
using socket_handle = int;
constexpr socket_handle invalid_socket_handle = -1;
#endif

namespace {

using namespace coinline::line_jack;
using clock_type = std::chrono::steady_clock;
constexpr auto media_period = std::chrono::milliseconds(20);
constexpr double pi = 3.14159265358979323846;

class audio_scheduling_scope {
public:
	audio_scheduling_scope()
	{
#ifdef _WIN32
		DWORD task_index = 0;
		m_task = AvSetMmThreadCharacteristicsW(L"Audio", &task_index);
#endif
	}
	~audio_scheduling_scope()
	{
#ifdef _WIN32
		if (m_task)
			AvRevertMmThreadCharacteristics(m_task);
#endif
	}
	bool active() const noexcept
	{
#ifdef _WIN32
		return m_task != nullptr;
#else
		return false;
#endif
	}
	audio_scheduling_scope(audio_scheduling_scope const &) = delete;
	audio_scheduling_scope &operator=(audio_scheduling_scope const &) = delete;
private:
#ifdef _WIN32
	HANDLE m_task = nullptr;
#endif
};

struct metrics {
	std::uint64_t ingress_packets = 0;
	std::uint64_t ingress_rejected = 0;
	std::uint64_t ingress_late_gaps = 0;
	std::uint64_t ingress_max_gap_ms = 0;
	std::uint64_t playout_ticks = 0;
	std::uint64_t playout_late_gaps = 0;
	std::uint64_t playout_max_gap_ms = 0;
	std::uint64_t jack_frames = 0;
	std::uint64_t jack_late_gaps = 0;
	std::uint64_t jack_max_gap_ms = 0;
	std::uint64_t missed_deadlines = 0;
};

std::uint64_t host_millis()
{
	return static_cast<std::uint64_t>(std::chrono::duration_cast<std::chrono::milliseconds>(
		clock_type::now().time_since_epoch()).count());
}

std::optional<std::uint64_t> parse_integer(char const *text)
{
	if (!text || !*text)
		return std::nullopt;
	char *end = nullptr;
	auto const value = std::strtoull(text, &end, 10);
	if (!end || *end)
		return std::nullopt;
	return value;
}

bool set_nonblocking(socket_handle handle)
{
#ifdef _WIN32
	u_long enabled = 1;
	return ioctlsocket(handle, FIONBIO, &enabled) == 0;
#else
	auto const flags = fcntl(handle, F_GETFL, 0);
	return flags >= 0 && fcntl(handle, F_SETFL, flags | O_NONBLOCK) == 0;
#endif
}

bool socket_would_block()
{
#ifdef _WIN32
	auto const error = WSAGetLastError();
	return error == WSAEWOULDBLOCK;
#else
	return errno == EAGAIN || errno == EWOULDBLOCK;
#endif
}

bool send_all(socket_handle handle, char const *data, std::size_t size)
{
	while (size) {
#ifdef _WIN32
		auto const amount = send(handle, data, static_cast<int>(std::min<std::size_t>(size, INT_MAX)), 0);
#else
		auto const amount = send(handle, data, size, 0);
#endif
		if (amount <= 0)
			return false;
		data += amount;
		size -= static_cast<std::size_t>(amount);
	}
	return true;
}

std::optional<std::vector<std::uint8_t>> decode_hex(std::string const &text)
{
	if (text.size() % 2)
		return std::nullopt;
	std::vector<std::uint8_t> bytes;
	bytes.reserve(text.size() / 2);
	auto nibble = [](char value) -> int {
		if (value >= '0' && value <= '9') return value - '0';
		if (value >= 'a' && value <= 'f') return value - 'a' + 10;
		if (value >= 'A' && value <= 'F') return value - 'A' + 10;
		return -1;
	};
	for (std::size_t index = 0; index < text.size(); index += 2) {
		auto const high = nibble(text[index]);
		auto const low = nibble(text[index + 1]);
		if (high < 0 || low < 0)
			return std::nullopt;
		bytes.push_back(static_cast<std::uint8_t>((high << 4) | low));
	}
	return bytes;
}

std::int16_t mulaw_decode(std::uint8_t value)
{
	value = static_cast<std::uint8_t>(~value);
	int sample = ((value & 0x0f) << 3) + 0x84;
	sample <<= (value & 0x70) >> 4;
	return static_cast<std::int16_t>((value & 0x80) ? (0x84 - sample) : (sample - 0x84));
}

std::uint8_t mulaw_encode(std::int16_t sample)
{
	constexpr std::array<int, 8> segment_end{0xff, 0x1ff, 0x3ff, 0x7ff, 0xfff, 0x1fff, 0x3fff, 0x7fff};
	int value = sample;
	int mask = 0xff;
	if (value < 0) {
		value = -value;
		mask = 0x7f;
	}
	value = std::min(value + 0x84, 0x7fff);
	auto const found = std::lower_bound(segment_end.begin(), segment_end.end(), value);
	if (found == segment_end.end())
		return static_cast<std::uint8_t>(0x7f ^ mask);
	auto const segment = static_cast<int>(found - segment_end.begin());
	auto const code = (segment << 4) | ((value >> (segment + 3)) & 0x0f);
	return static_cast<std::uint8_t>(code ^ mask);
}

std::uint16_t read_u16(std::uint8_t const *data)
{
	return static_cast<std::uint16_t>((data[0] << 8) | data[1]);
}

std::uint32_t read_u32(std::uint8_t const *data)
{
	return (static_cast<std::uint32_t>(data[0]) << 24)
		| (static_cast<std::uint32_t>(data[1]) << 16)
		| (static_cast<std::uint32_t>(data[2]) << 8)
		| data[3];
}

void write_u16(std::uint8_t *data, std::uint16_t value)
{
	data[0] = static_cast<std::uint8_t>(value >> 8);
	data[1] = static_cast<std::uint8_t>(value);
}

void write_u32(std::uint8_t *data, std::uint32_t value)
{
	data[0] = static_cast<std::uint8_t>(value >> 24);
	data[1] = static_cast<std::uint8_t>(value >> 16);
	data[2] = static_cast<std::uint8_t>(value >> 8);
	data[3] = static_cast<std::uint8_t>(value);
}

struct parsed_rtp {
	std::uint16_t sequence = 0;
	std::uint32_t timestamp = 0;
	std::uint32_t ssrc = 0;
	bool marker = false;
	pcm_frame samples{};
};

std::optional<parsed_rtp> parse_pcmu_rtp(std::uint8_t const *packet, std::size_t size)
{
	if (size < 12 || (packet[0] >> 6) != 2 || (packet[1] & 0x7f) != 0)
		return std::nullopt;
	auto offset = std::size_t(12 + 4 * (packet[0] & 0x0f));
	if (offset > size)
		return std::nullopt;
	if (packet[0] & 0x10) {
		if (offset + 4 > size)
			return std::nullopt;
		auto const words = read_u16(packet + offset + 2);
		offset += 4 + std::size_t(words) * 4;
		if (offset > size)
			return std::nullopt;
	}
	auto end = size;
	if (packet[0] & 0x20) {
		auto const padding = packet[size - 1];
		if (!padding || padding > end - offset)
			return std::nullopt;
		end -= padding;
	}
	if (end - offset != pcm_frame_samples)
		return std::nullopt;
	parsed_rtp result;
	result.sequence = read_u16(packet + 2);
	result.timestamp = read_u32(packet + 4);
	result.ssrc = read_u32(packet + 8);
	result.marker = (packet[1] & 0x80) != 0;
	for (std::size_t index = 0; index < pcm_frame_samples; ++index)
		result.samples[index] = mulaw_decode(packet[offset + index]);
	return result;
}

class command_queue {
public:
	void push(std::string value)
	{
		std::lock_guard<std::mutex> lock(m_mutex);
		m_commands.push_back(std::move(value));
	}

	std::optional<std::string> pop()
	{
		std::lock_guard<std::mutex> lock(m_mutex);
		if (m_commands.empty())
			return std::nullopt;
		auto result = std::move(m_commands.front());
		m_commands.pop_front();
		return result;
	}

private:
	std::mutex m_mutex;
	std::deque<std::string> m_commands;
};

class worker {
public:
	worker(socket_handle rtp, socket_handle jack, sockaddr_in peer, bool trace)
		: m_rtp(rtp), m_jack(jack), m_peer(peer), m_trace(trace), m_playout(3, 32, 3)
	{
		auto const seed = static_cast<std::uint64_t>(clock_type::now().time_since_epoch().count());
		m_out_sequence = static_cast<std::uint16_t>(seed);
		m_out_timestamp = static_cast<std::uint32_t>(seed >> 8);
		m_out_ssrc = static_cast<std::uint32_t>((seed >> 32) ^ seed);
	}

	int run()
	{
		audio_scheduling_scope scheduling;
#ifdef _WIN32
		std::cout << "media worker Windows Audio scheduling=" << int(scheduling.active()) << '\n' << std::flush;
#endif
		if (!set_nonblocking(m_rtp)) {
			std::cerr << "media worker could not set RTP socket nonblocking\n";
			return 2;
		}
		m_input = std::thread([this] {
			audio_scheduling_scope input_scheduling;
			std::string line;
			while (std::getline(std::cin, line)) {
				m_commands.push(line);
				if (line == "Q")
					return;
			}
			m_stop.store(true);
		});

		auto next_tick = clock_type::now() + media_period;
		while (!m_stop.load()) {
			receive_packets();
			process_commands();
			drain_jack();
			auto now = clock_type::now();
			if (now >= next_tick) {
				auto const late = now - next_tick;
				if (late >= media_period) {
					++m_metrics.missed_deadlines;
					next_tick = now;
				}
				on_tick();
				next_tick += media_period;
				continue;
			}
			auto const remaining = std::chrono::duration_cast<std::chrono::microseconds>(next_tick - now);
			timeval timeout{};
			timeout.tv_sec = static_cast<long>(remaining.count() / 1'000'000);
			timeout.tv_usec = static_cast<long>(remaining.count() % 1'000'000);
			fd_set read_set;
			FD_ZERO(&read_set);
			FD_SET(m_rtp, &read_set);
#ifdef _WIN32
			select(0, &read_set, nullptr, nullptr, &timeout);
#else
			select(m_rtp + 1, &read_set, nullptr, nullptr, &timeout);
#endif
		}
		print_summary();
		if (m_input.joinable())
			m_input.join();
		return 0;
	}

private:
	void receive_packets()
	{
		std::array<std::uint8_t, 2048> packet{};
		for (;;) {
			sockaddr_in source{};
#ifdef _WIN32
			int source_size = sizeof(source);
			auto const size = recvfrom(m_rtp, reinterpret_cast<char *>(packet.data()), static_cast<int>(packet.size()),
				0, reinterpret_cast<sockaddr *>(&source), &source_size);
#else
			socklen_t source_size = sizeof(source);
			auto const size = recvfrom(m_rtp, packet.data(), packet.size(), 0,
				reinterpret_cast<sockaddr *>(&source), &source_size);
#endif
			if (size < 0) {
				if (!socket_would_block())
					m_stop.store(true);
				return;
			}
			if (source.sin_addr.s_addr != m_peer.sin_addr.s_addr || source.sin_port != m_peer.sin_port) {
				++m_metrics.ingress_rejected;
				continue;
			}
			auto decoded = parse_pcmu_rtp(packet.data(), static_cast<std::size_t>(size));
			if (!decoded) {
				++m_metrics.ingress_rejected;
				continue;
			}
			if (m_ssrc && *m_ssrc != decoded->ssrc) {
				m_playout.reset();
				std::cout << "media worker RTP source changed; playout reset\n" << std::flush;
			}
			m_ssrc = decoded->ssrc;
			auto const now_ms = host_millis();
			auto const gap = m_last_ingress_ms ? now_ms - *m_last_ingress_ms : 0;
			m_last_ingress_ms = now_ms;
			++m_metrics.ingress_packets;
			m_metrics.ingress_max_gap_ms = std::max(m_metrics.ingress_max_gap_ms, gap);
			if (gap >= 40) ++m_metrics.ingress_late_gaps;
			if (m_trace && (m_metrics.ingress_packets == 1 || gap >= 40))
				std::cout << "media worker RTP ingress host_ms=" << now_ms << " gap_ms=" << gap
					<< " seq=" << decoded->sequence << " timestamp=" << decoded->timestamp
					<< " marker=" << int(decoded->marker) << " bytes=160\n" << std::flush;
			auto const accepted = m_playout.push(decoded->sequence, decoded->timestamp, decoded->samples,
				decoded->marker);
			if (accepted != packet_result::accepted) {
				++m_metrics.ingress_rejected;
				if (m_trace && m_metrics.ingress_rejected <= 8)
					std::cout << "media worker RTP rejected seq=" << decoded->sequence
						<< " timestamp=" << decoded->timestamp << " result=" << static_cast<int>(accepted)
						<< " marker=" << int(decoded->marker) << '\n' << std::flush;
			}
		}
	}

	void process_commands()
	{
		while (auto command = m_commands.pop()) {
			if (*command == "Q") {
				m_stop.store(true);
				return;
			}
			if (command->size() < 2)
				continue;
			if ((*command)[0] == 'J') {
				if (auto bytes = decode_hex(command->substr(1)); bytes && !bytes->empty()) {
					if (!send_all(m_jack, reinterpret_cast<char const *>(bytes->data()), bytes->size())) {
						m_stop.store(true);
					} else {
						std::string const controls(bytes->begin(), bytes->end());
						if (controls == "B1\n" || controls.starts_with("B1\n")
								|| controls.find("\nB1\n") != std::string::npos)
							m_jack_enabled = true;
					}
				}
			} else if ((*command)[0] == 'M') {
				if (auto bytes = decode_hex(command->substr(1)); bytes && !(bytes->size() % 2)) {
					for (std::size_t index = 0; index < bytes->size(); index += 2) {
						auto const sample = static_cast<std::uint16_t>((*bytes)[index]
							| (static_cast<std::uint16_t>((*bytes)[index + 1]) << 8));
						m_microphone.push_back(static_cast<std::int16_t>(sample));
					}
					while (m_microphone.size() > 16000)
						m_microphone.pop_front();
				}
			} else if ((*command)[0] == 'D' && command->size() == 2) {
				queue_dtmf((*command)[1]);
			}
		}
	}

	void queue_dtmf(char digit)
	{
		if (m_trace)
			std::cout << "media worker DTMF command host_ms=" << host_millis()
				<< " digit=" << digit << '\n' << std::flush;
		std::string const keys[] = {"123A", "456B", "789C", "*0#D"};
		int const lows[] = {697, 770, 852, 941};
		int const highs[] = {1209, 1336, 1477, 1633};
		for (std::size_t row = 0; row < 4; ++row) {
			auto const column = keys[row].find(digit);
			if (column == std::string::npos)
				continue;
			for (int index = 0; index < 480; ++index) {
				auto const sample = 5000.0 * (std::sin(2.0 * pi * lows[row] * index / 8000.0)
					+ std::sin(2.0 * pi * highs[column] * index / 8000.0));
				m_tones.push_back(static_cast<std::int16_t>(std::clamp(sample, -32768.0, 32767.0)));
			}
			m_tones.insert(m_tones.end(), 480, 0);
			return;
		}
	}

	void on_tick()
	{
		auto const tick_ms = host_millis();
		auto const tick_gap = m_last_tick_ms ? tick_ms - *m_last_tick_ms : 0;
		m_last_tick_ms = tick_ms;
		++m_metrics.playout_ticks;
		m_metrics.playout_max_gap_ms = std::max(m_metrics.playout_max_gap_ms, tick_gap);
		if (tick_gap >= 40) ++m_metrics.playout_late_gaps;
		if (m_trace && (m_metrics.playout_ticks == 1 || tick_gap >= 40))
			std::cout << "media worker playout host_ms=" << tick_ms << " gap_ms=" << tick_gap
				<< " queue=" << m_playout.depth() << '\n' << std::flush;

		send_outgoing_rtp();
		if (m_gap_since && clock_type::now() - *m_gap_since >= media_period) {
			auto const result = m_playout.tick();
			if (result.state == playout_state::concealment)
				send_jack_frame(result.samples, true);
			m_gap_since.reset();
			drain_jack();
		}
	}

	void drain_jack()
	{
		if (!m_jack_enabled)
			return;
		// The emulator owns the analogue sample clock and its bounded input
		// cushion. Forward ordered complete packets without adding another
		// playout delay. A missing sequence is considered only when a later
		// packet proves a hole; suppressed silence does not invent packets.
		while (m_playout.depth()) {
			auto const result = m_playout.tick(false);
			if (result.state != playout_state::audio) {
				if (m_playout.started() && !m_gap_since)
					m_gap_since = clock_type::now();
				return;
			}
			m_gap_since.reset();
			send_jack_frame(result.samples, false);
		}
		m_gap_since.reset();
	}

	void send_outgoing_rtp()
	{
		std::array<std::uint8_t, 12 + pcm_frame_samples> packet{};
		packet[0] = 0x80;
		packet[1] = 0;
		write_u16(packet.data() + 2, m_out_sequence++);
		write_u32(packet.data() + 4, m_out_timestamp);
		write_u32(packet.data() + 8, m_out_ssrc);
		m_out_timestamp += pcm_frame_samples;
		auto const tones_before = m_tones.size();
		for (std::size_t index = 0; index < pcm_frame_samples; ++index) {
			std::int16_t sample = 0;
			if (!m_microphone.empty()) {
				sample = m_microphone.front();
				m_microphone.pop_front();
			}
			if (!m_tones.empty()) {
				sample = m_tones.front();
				m_tones.pop_front();
			}
			packet[12 + index] = mulaw_encode(sample);
		}
#ifdef _WIN32
		sendto(m_rtp, reinterpret_cast<char const *>(packet.data()), static_cast<int>(packet.size()), 0,
			reinterpret_cast<sockaddr const *>(&m_peer), sizeof(m_peer));
#else
		sendto(m_rtp, packet.data(), packet.size(), 0,
			reinterpret_cast<sockaddr const *>(&m_peer), sizeof(m_peer));
#endif
		if (m_trace && tones_before && tones_before % 960 == 0)
			std::cout << "media worker DTMF RTP start host_ms=" << host_millis()
				<< " seq=" << static_cast<std::uint16_t>(m_out_sequence - 1)
				<< " timestamp=" << (m_out_timestamp - pcm_frame_samples) << '\n' << std::flush;
	}

	void send_jack_frame(pcm_frame const &samples, bool concealed)
	{
		static char const hex[] = "0123456789abcdef";
		std::array<char, 2 + pcm_frame_samples * 4> line{};
		line[0] = 'W';
		std::size_t offset = 1;
		for (auto const sample : samples) {
			auto const value = static_cast<std::uint16_t>(sample);
			for (auto const byte : {static_cast<std::uint8_t>(value), static_cast<std::uint8_t>(value >> 8)}) {
				line[offset++] = hex[byte >> 4];
				line[offset++] = hex[byte & 0x0f];
			}
		}
		line[offset++] = '\n';
		if (!send_all(m_jack, line.data(), offset)) {
			m_stop.store(true);
			return;
		}
		auto const now_ms = host_millis();
		auto const gap = m_last_jack_ms ? now_ms - *m_last_jack_ms : 0;
		m_last_jack_ms = now_ms;
		++m_metrics.jack_frames;
		m_metrics.jack_max_gap_ms = std::max(m_metrics.jack_max_gap_ms, gap);
		if (gap >= 40) ++m_metrics.jack_late_gaps;
		if (m_trace && (m_metrics.jack_frames == 1 || gap >= 40 || concealed))
			std::cout << "media worker W egress host_ms=" << now_ms << " gap_ms=" << gap
				<< " frame=" << m_metrics.jack_frames << " concealed=" << int(concealed) << '\n' << std::flush;
	}

	void print_summary()
	{
		auto const &queue = m_playout.telemetry();
		std::cout << "media worker summary ingress_packets=" << m_metrics.ingress_packets
			<< " ingress_rejected=" << m_metrics.ingress_rejected
			<< " ingress_late_gaps=" << m_metrics.ingress_late_gaps
			<< " ingress_max_gap_ms=" << m_metrics.ingress_max_gap_ms
			<< " playout_ticks=" << m_metrics.playout_ticks
			<< " playout_late_gaps=" << m_metrics.playout_late_gaps
			<< " playout_max_gap_ms=" << m_metrics.playout_max_gap_ms
			<< " W_frames=" << m_metrics.jack_frames
			<< " W_late_gaps=" << m_metrics.jack_late_gaps
			<< " W_max_gap_ms=" << m_metrics.jack_max_gap_ms
			<< " missed_deadlines=" << m_metrics.missed_deadlines
			<< " queue_max=" << queue.maximum_depth
			<< " duplicate=" << queue.duplicate
			<< " late=" << queue.late
			<< " bad_timestamp=" << queue.invalid_timestamp
			<< " overflow=" << queue.overflow
			<< " concealed=" << queue.concealed
			<< " starvation=" << queue.starvation
			<< " talkspurt_reanchors=" << queue.talkspurt_reanchors << '\n' << std::flush;
	}

	socket_handle m_rtp = invalid_socket_handle;
	socket_handle m_jack = invalid_socket_handle;
	sockaddr_in m_peer{};
	bool m_trace = false;
	bool m_jack_enabled = false;
	std::atomic<bool> m_stop{false};
	command_queue m_commands;
	std::thread m_input;
	rtp_playout m_playout;
	std::optional<std::uint32_t> m_ssrc;
	std::deque<std::int16_t> m_microphone;
	std::deque<std::int16_t> m_tones;
	std::uint16_t m_out_sequence = 0;
	std::uint32_t m_out_timestamp = 0;
	std::uint32_t m_out_ssrc = 0;
	std::optional<std::uint64_t> m_last_ingress_ms;
	std::optional<std::uint64_t> m_last_tick_ms;
	std::optional<std::uint64_t> m_last_jack_ms;
	std::optional<clock_type::time_point> m_gap_since;
	metrics m_metrics;
};

} // namespace

int main(int argc, char *argv[])
{
	std::optional<std::uint64_t> rtp_value;
	std::optional<std::uint64_t> jack_value;
	std::string peer_address;
	std::optional<std::uint64_t> peer_port;
	bool trace = false;
	bool shared_sockets = false;
	for (int index = 1; index < argc; ++index) {
		std::string const option = argv[index];
		if (option == "--trace") trace = true;
		else if (option == "--shared-sockets") shared_sockets = true;
		else if (index + 1 >= argc) {
			std::cerr << "missing value for " << option << '\n';
			return 2;
		} else if (option == "--rtp-socket") rtp_value = parse_integer(argv[++index]);
		else if (option == "--jack-socket") jack_value = parse_integer(argv[++index]);
		else if (option == "--peer") peer_address = argv[++index];
		else if (option == "--port") peer_port = parse_integer(argv[++index]);
		else {
			std::cerr << "unknown option " << option << '\n';
			return 2;
		}
	}
	if ((!shared_sockets && (!rtp_value || !jack_value)) || peer_address.empty()
			|| !peer_port || !*peer_port || *peer_port > 65535) {
		std::cerr << "usage: coinline-media-worker (--rtp-socket N --jack-socket N | --shared-sockets)"
			" --peer IPv4 --port N [--trace]\n";
		return 2;
	}
#ifdef _WIN32
	WSADATA data{};
	if (WSAStartup(MAKEWORD(2, 2), &data) != 0)
		return 2;
	if (shared_sockets) {
		std::string rtp_share;
		std::string jack_share;
		if (!std::getline(std::cin, rtp_share) || !std::getline(std::cin, jack_share)
				|| rtp_share.empty() || rtp_share[0] != 'R'
				|| jack_share.empty() || jack_share[0] != 'S') {
			std::cerr << "media worker did not receive both shared sockets\n";
			return 2;
		}
		auto rtp_info = decode_hex(rtp_share.substr(1));
		auto jack_info = decode_hex(jack_share.substr(1));
		auto open_shared = [](std::optional<std::vector<std::uint8_t>> const &bytes) -> socket_handle {
			if (!bytes)
				return invalid_socket_handle;
			if (bytes->size() == sizeof(WSAPROTOCOL_INFOA)) {
				WSAPROTOCOL_INFOA info{};
				std::memcpy(&info, bytes->data(), sizeof(info));
				return WSASocketA(FROM_PROTOCOL_INFO, FROM_PROTOCOL_INFO, FROM_PROTOCOL_INFO,
					&info, 0, 0);
			}
			if (bytes->size() == sizeof(WSAPROTOCOL_INFOW)) {
				WSAPROTOCOL_INFOW info{};
				std::memcpy(&info, bytes->data(), sizeof(info));
				return WSASocketW(FROM_PROTOCOL_INFO, FROM_PROTOCOL_INFO, FROM_PROTOCOL_INFO,
					&info, 0, 0);
			}
			return invalid_socket_handle;
		};
		auto const shared_rtp = open_shared(rtp_info);
		auto const shared_jack = open_shared(jack_info);
		if (shared_rtp == invalid_socket_handle || shared_jack == invalid_socket_handle) {
			std::cerr << "media worker could not open shared sockets\n";
			return 2;
		}
		rtp_value = static_cast<std::uint64_t>(shared_rtp);
		jack_value = static_cast<std::uint64_t>(shared_jack);
	}
#else
	if (shared_sockets) {
		std::cerr << "shared socket transfer is only available on Windows\n";
		return 2;
	}
#endif
	sockaddr_in peer{};
	peer.sin_family = AF_INET;
	peer.sin_port = htons(static_cast<std::uint16_t>(*peer_port));
	if (inet_pton(AF_INET, peer_address.c_str(), &peer.sin_addr) != 1) {
		std::cerr << "media worker peer must be a resolved IPv4 address\n";
		return 2;
	}
	auto const rtp_socket = static_cast<socket_handle>(*rtp_value);
	auto const jack_socket = static_cast<socket_handle>(*jack_value);
	worker instance(rtp_socket, jack_socket, peer, trace);
	auto const result = instance.run();
#ifdef _WIN32
	closesocket(rtp_socket);
	closesocket(jack_socket);
	WSACleanup();
#endif
	return result;
}
