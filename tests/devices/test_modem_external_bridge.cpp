// SPDX-License-Identifier: GPL-2.0-or-later
#include "millennium_modem_model.h"

#include <chrono>
#include <cstdlib>
#include <iostream>
#include <string>
#include <thread>
#include <vector>
#if defined(_WIN32)
#include <winsock2.h>
#include <ws2tcpip.h>
using socket_type = SOCKET;
using address_length = int;
constexpr socket_type invalid_socket = INVALID_SOCKET;
#else
#include <arpa/inet.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <unistd.h>
using socket_type = int;
using address_length = socklen_t;
constexpr socket_type invalid_socket = -1;
#endif

namespace {
struct handle {
	socket_type value = invalid_socket;
	~handle() { close(); }
	void close() {
		if (value == invalid_socket) return;
#if defined(_WIN32)
		::closesocket(value);
#else
		::close(value);
#endif
		value = invalid_socket;
	}
};
void setting(char const *name, std::string const &value) {
#if defined(_WIN32)
	_putenv_s(name, value.c_str());
#else
	setenv(name, value.c_str(), 1);
#endif
}
bool readable(socket_type socket) {
	fd_set set; FD_ZERO(&set); FD_SET(socket, &set);
	timeval wait{}; wait.tv_usec = 20000;
	return ::select(int(socket) + 1, &set, nullptr, nullptr, &wait) > 0;
}
bool exact(handle &peer, std::vector<std::uint8_t> const &expected) {
	std::vector<std::uint8_t> bytes;
	for (unsigned i = 0; i < 100 && bytes.size() < expected.size(); ++i) {
		if (!readable(peer.value)) continue;
		char data[4096];
		int n = int(::recv(peer.value, data, int(std::min(sizeof(data), expected.size() - bytes.size())), 0));
		if (n <= 0) return false;
		bytes.insert(bytes.end(), data, data + n);
	}
	return bytes == expected;
}
std::vector<std::uint8_t> packet(unsigned kind, std::vector<std::uint8_t> payload = {}) {
	std::vector<std::uint8_t> result{'C','M',1,std::uint8_t(kind),std::uint8_t(payload.size()),std::uint8_t(payload.size() >> 8)};
	result.insert(result.end(), payload.begin(), payload.end()); return result;
}
bool send_bytes(handle &peer, std::vector<std::uint8_t> const &bytes) {
	return ::send(peer.value, reinterpret_cast<char const *>(bytes.data()), int(bytes.size()), 0) == int(bytes.size());
}
void polls(millennium_modem_model &modem, unsigned count = 25) {
	for (unsigned i=0; i<count; ++i) {
		modem.poll_ncc_link(100.0 + i * .001);
		std::this_thread::sleep_for(std::chrono::milliseconds(1));
	}
}
bool dial(millennium_modem_model &modem, handle &server, handle &peer) {
	modem.reset(); modem.set_line_present(true); modem.note_modem_relay(true, 0);
	double now = 0;
	for (char value : std::string("2130706433")) { modem.note_outpulse_digit(value, now); now += .1; }
	modem.poll_ncc_link(3);
	if (!readable(server.value)) return false;
	peer.value = ::accept(server.value, nullptr, nullptr);
	if (peer.value == invalid_socket) return false;
	polls(modem, 2);
	std::string payload="ncc:2130706433";
	return exact(peer, packet(1,{payload.begin(),payload.end()}));
}
int fail(char const *why) { std::cerr << why << '\n'; return 1; }
}

int main() {
#if defined(_WIN32)
	WSADATA winsock{};
	if (WSAStartup(MAKEWORD(2,2), &winsock) != 0) return fail("Winsock initialization failed");
#endif
	handle server; server.value=::socket(AF_INET,SOCK_STREAM,IPPROTO_TCP);
	sockaddr_in addr{};addr.sin_family=AF_INET;addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
	address_length size=sizeof(addr);
	if (server.value==invalid_socket || ::bind(server.value,reinterpret_cast<sockaddr*>(&addr),size)
		|| ::getsockname(server.value,reinterpret_cast<sockaddr*>(&addr),&size) || ::listen(server.value,2))
		return fail("Loopback listener failed");
	setting("COINLINE_NCC_PORT",std::to_string(ntohs(addr.sin_port)));
	setting("COINLINE_MODEM_BRIDGE_PORT",std::to_string(ntohs(addr.sin_port)));
	setting("COINLINE_MODEM_TRANSPORT","bridge-v1");
	millennium_modem_model modem;
	for (auto const &bad : std::vector<std::vector<std::uint8_t>>{
		packet(2,{0x02}),packet(3,{1}),{'X','M',1,5,0,0},{'C','M',2,5,0,0},{'C','M',1,2,1,16}}) {
		handle peer;
		if (!dial(modem,server,peer)) return fail("External transport did not send a dial frame");
		if (modem.dcd()) return fail("TCP handshake asserted external carrier");
		if (!send_bytes(peer,bad)) return fail("Malformed frame send failed");
		polls(modem);
		if (modem.ncc_link_up() || modem.dcd()) return fail("Malformed or premature event was accepted");
		modem.poll_ncc_link(300);
		if (readable(server.value)) return fail("Failed external call silently redialed");
		modem.note_modem_relay(false,301);
	}
	{
		handle peer;
		if (!dial(modem,server,peer)) return fail("External redial failed");
		polls(modem);
		if (modem.dcd()) return fail("Elapsed model time asserted external carrier");
		auto answer=packet(5);
		if (!send_bytes(peer,{answer.begin(),answer.begin()+3})) return fail("Fragment send failed");
		polls(modem);
		if (modem.dcd()) return fail("Incomplete answer asserted carrier");
		if (!send_bytes(peer,{answer.begin()+3,answer.end()})) return fail("Answer suffix send failed");
		polls(modem);
		if (modem.dcd()) return fail("Answer without carrier asserted DCD");
		if (!send_bytes(peer,packet(3,{1}))) return fail("Carrier event send failed");
		polls(modem);
		if (!modem.dcd()) return fail("Confirmed external carrier did not reach DCD");
		std::vector<std::uint8_t> data;for(unsigned i=0;i<256;++i)data.push_back(std::uint8_t(i));
		if (!send_bytes(peer,packet(2,data))) return fail("Binary response send failed");
		polls(modem);
		std::vector<std::uint8_t> received;std::uint8_t value;
		while (modem.take_ncc_rx(value)) received.push_back(value);
		if (received!=data) return fail("External binary RX changed or included control framing");
		std::vector<std::uint8_t> large(4096,0xa5),tail(16,0x5a);
		auto combined=packet(2,large);auto next=packet(2,tail);
		combined.insert(combined.end(),next.begin(),next.end());
		if (!send_bytes(peer,combined)) return fail("Coalesced maximum frame send failed");
		polls(modem,100);received.clear();
		while(modem.take_ncc_rx(value))received.push_back(value);
		large.insert(large.end(),tail.begin(),tail.end());
		if(received!=large) return fail("Coalesced maximum frame was lost or changed");
		for(auto byte:data)modem.note_tx(byte);
		polls(modem);
		if (!exact(peer,packet(2,data))) return fail("External binary TX changed");
		if (!send_bytes(peer,packet(3,{0}))) return fail("Carrier loss send failed");
		polls(modem);
		if (modem.dcd() || modem.ncc_link_up()) return fail("External carrier loss was ignored");
		modem.note_modem_relay(false,301);
	}
	{
		handle peer;
		if (!dial(modem,server,peer)) return fail("DTR test dial failed");
		if (!send_bytes(peer,packet(5)) || !send_bytes(peer,packet(3,{1}))) return fail("DTR setup send failed");
		polls(modem);
		modem.set_dtr(true);modem.set_dtr(false);
		if (modem.dcd() || modem.ncc_link_up()) return fail("DTR drop left the external call active");
	}
	setting("COINLINE_MODEM_TRANSPORT","unsupported");
	{
		handle peer;
		modem.reset();modem.note_modem_relay(true,0);
		double t=0;for(char c:std::string("2130706433")){modem.note_outpulse_digit(c,t);t+=.1;}
		polls(modem);
		if (modem.ncc_link_up() || readable(server.value)) return fail("Invalid mode fell back to raw TCP");
	}
	std::cout << "External modem dial, carrier gates, binary bytes, failure and DTR lifecycle passed\n";
	return 0;
}
