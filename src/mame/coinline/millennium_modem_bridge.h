// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

namespace millennium_modem_bridge {
constexpr std::size_t max_payload = 4096;
enum kind : std::uint8_t { dial = 1, data = 2, carrier = 3, failure = 4, answered = 5 };

inline std::vector<std::uint8_t> frame(kind type, std::uint8_t const *bytes, std::size_t size)
{
	if (size > max_payload)
		return {};
	std::vector<std::uint8_t> result{'C', 'M', 1, type,
		std::uint8_t(size & 255), std::uint8_t(size >> 8)};
	if (size)
		result.insert(result.end(), bytes, bytes + size);
	return result;
}

// Returns 1 for one complete frame, 0 for incomplete input, -1 for refusal.
inline int take(std::vector<std::uint8_t> &pending, kind &type, std::vector<std::uint8_t> &payload)
{
	if (pending.size() < 6)
		return 0;
	std::size_t const size = pending[4] | (std::size_t(pending[5]) << 8);
	if (pending[0] != 'C' || pending[1] != 'M' || pending[2] != 1
		|| pending[3] < dial || pending[3] > answered || size > max_payload)
		return -1;
	if (pending.size() < size + 6)
		return 0;
	type = kind(pending[3]);
	payload.assign(pending.begin() + 6, pending.begin() + 6 + size);
	pending.erase(pending.begin(), pending.begin() + 6 + size);
	return 1;
}
} // namespace millennium_modem_bridge
