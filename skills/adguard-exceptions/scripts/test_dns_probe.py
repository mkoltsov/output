"""Offline packet fixtures only: no sockets or live configuration."""
import argparse
import contextlib
import io
import ipaddress
import struct
import unittest
from unittest.mock import patch

import dns_probe as probe


def response(qtype=1, value="192.0.2.9", flags=0x8180):
    question = probe.make_query("example.org", qtype, 1234)[12:]
    data = ipaddress.ip_address(value).packed
    return struct.pack("!HHHHHH", 1234, flags, 1, 1, 0, 0) + question + b"\xc0\x0c" + struct.pack("!HHIH", qtype, 1, 60, len(data)) + data


class PacketTests(unittest.TestCase):
    def test_a_and_aaaa_answers(self):
        for typ, address in [(1, "192.0.2.9"), (28, "2001:db8::9")]:
            result = probe.parse_response(response(typ, address), 1234, "example.org", typ)
            self.assertEqual(result["answers"][0]["value"], address)
            self.assertEqual(result["answers"][0]["ttl_seconds"], 60)

    def test_sinkhole_is_observation_not_policy_classification(self):
        result = probe.parse_response(response(value="0.0.0.0"), 1234, "example.org", 1)
        self.assertEqual(result["answers"][0]["value"], "0.0.0.0")
        self.assertNotIn("blocked", result)

    def test_cname_compression(self):
        question = probe.make_query("example.org", 1, 1234)[12:]
        alias = b"\x03www\xc0\x0c"
        raw = struct.pack("!HHHHHH", 1234, 0x8180, 1, 1, 0, 0) + question + b"\xc0\x0c" + struct.pack("!HHIH", 5, 1, 60, len(alias)) + alias
        self.assertEqual(probe.parse_response(raw, 1234, "example.org", 1)["answers"][0]["value"], "www.example.org.")

    def test_mismatched_id_and_question_rejected(self):
        for ident, name, typ in [(7, "example.org", 1), (1234, "example.net", 1), (1234, "example.org", 28)]:
            with self.assertRaises(probe.DNSProbeError):
                probe.parse_response(response(), ident, name, typ)

    def test_pointer_cycle_rejected(self):
        with self.assertRaises(probe.DNSProbeError):
            probe.read_name(b"\xc0\x00", 0)

    def test_short_and_malformed_address_rejected(self):
        for raw in [b"short", response()[:-1]]:
            with self.assertRaises(probe.DNSProbeError):
                probe.parse_response(raw, 1234, "example.org", 1)

    def test_truncated_and_nxdomain_remain_distinct(self):
        self.assertTrue(probe.parse_response(response(flags=0x8380), 1234, "example.org", 1)["truncated"])
        question = probe.make_query("example.org", 1, 1234)[12:]
        raw = struct.pack("!HHHHHH", 1234, 0x8183, 1, 0, 0, 0) + question
        result = probe.parse_response(raw, 1234, "example.org", 1)
        self.assertEqual(result["status"], "NXDOMAIN")
        self.assertEqual(result["answers"], [])

    def test_invalid_cli_input_does_not_query(self):
        cases = [
            ["--server", "192.0.2.53", "--name", "https://example.org"],
            ["--server", "192.0.2.53", "--source", "2001:db8::1", "--name", "example.org"],
            ["--server", "192.0.2.53", "--name", "example.org", "--timeout", "99"],
            ["--serv", "192.0.2.53", "--name", "example.org"],
        ]
        with patch.object(probe, "query", side_effect=AssertionError("network must not run")) as query:
            for case in cases:
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    probe.main(case)
            query.assert_not_called()

    def test_name_and_ip_validation(self):
        self.assertEqual(probe.domain("EXAMPLE.ORG."), "example.org")
        self.assertEqual(probe.domain("b\u00fccher.example"), "xn--bcher-kva.example")
        for value in ["https://example.org", "0.0.0.0", "ff02::1"]:
            with self.assertRaises(argparse.ArgumentTypeError):
                probe.ip_literal(value)

    def test_query_binds_source_and_reports_observed_address(self):
        class FakeSocket:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def settimeout(self, value): self.timeout = value
            def bind(self, value): self.bound = value
            def connect(self, value): self.endpoint = value
            def send(self, value): self.sent = value
            def getsockname(self): return ("192.0.2.44", 4242)
            def recv(self, limit): return response()
        fake = FakeSocket()
        def address(host, port, *args):
            return [(probe.socket.AF_INET, probe.socket.SOCK_DGRAM, 0, "", (host, port))]
        with patch.object(probe.socket, "socket", return_value=fake), patch.object(probe.socket, "getaddrinfo", side_effect=address), patch.object(probe.secrets, "randbits", return_value=1234):
            result = probe.query("192.0.2.53", "192.0.2.44", "example.org", "A", 2)
        self.assertEqual(fake.bound, ("192.0.2.44", 0))
        self.assertEqual(fake.endpoint, ("192.0.2.53", 53))
        self.assertEqual(fake.sent, probe.make_query("example.org", 1, 1234))
        self.assertEqual(result["source_ip"], "192.0.2.44")
        self.assertEqual(result["status"], "NOERROR")

    def test_oversized_udp_cannot_look_like_a_complete_answer(self):
        prefix = response()
        oversized = prefix + b"\0" * (8193 - len(prefix))
        class FakeSocket:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def settimeout(self, value): pass
            def connect(self, value): pass
            def send(self, value): pass
            def getsockname(self): return ("192.0.2.44", 4242)
            def recv(self, limit):
                self.recv_limit = limit
                return oversized[:limit]
        fake = FakeSocket()
        address = [(probe.socket.AF_INET, probe.socket.SOCK_DGRAM, 0, "", ("192.0.2.53", 53))]
        with patch.object(probe.socket, "socket", return_value=fake), patch.object(probe.socket, "getaddrinfo", return_value=address), patch.object(probe.secrets, "randbits", return_value=1234):
            result = probe.query("192.0.2.53", None, "example.org", "A", 2)
        self.assertEqual(fake.recv_limit, 8193)
        self.assertEqual(result.get("error_code"), "invalid_dns_packet")
        self.assertNotIn("status", result)


if __name__ == "__main__":
    unittest.main()
