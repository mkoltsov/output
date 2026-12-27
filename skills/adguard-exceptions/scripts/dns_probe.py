#!/usr/bin/env python3
"""Bounded read-only DNS observations; no policy decisions or configuration writes."""
import argparse
import concurrent.futures
import datetime
import ipaddress
import json
import secrets
import socket
import struct
import time

TYPES = {"A": 1, "AAAA": 28}


class DNSProbeError(ValueError):
    pass


def domain(value):
    try:
        value = value.rstrip(".").encode("idna").decode("ascii").lower()
        labels = value.split(".")
        if len(value) > 253 or any(not x or len(x) > 63 or
                any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-_" for c in x)
                for x in labels):
            raise ValueError
        return value
    except (ValueError, UnicodeError):
        raise argparse.ArgumentTypeError("valid DNS name required") from None


def ip_literal(value):
    try:
        address = ipaddress.ip_address(value.split("%", 1)[0])
        if address.is_unspecified or address.is_multicast:
            raise ValueError
        if "%" in value and (address.version != 6 or not value.split("%", 1)[1] or
                any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-"
                    for c in value.split("%", 1)[1])):
            raise ValueError
        return value
    except ValueError:
        raise argparse.ArgumentTypeError("unicast IP literal required") from None


def make_query(name, qtype, ident):
    encoded = b"".join(bytes([len(x)]) + x.encode("ascii") for x in name.split(".")) + b"\0"
    return struct.pack("!HHHHHH", ident, 0x100, 1, 0, 0, 0) + encoded + struct.pack("!HH", qtype, 1)


def read_name(raw, position):
    labels, seen, end = [], set(), None
    while True:
        if position >= len(raw) or position in seen or len(seen) >= 128:
            raise DNSProbeError("invalid_dns_name")
        seen.add(position)
        length = raw[position]
        position += 1
        if length & 0xC0 == 0xC0:
            if position >= len(raw):
                raise DNSProbeError("invalid_dns_pointer")
            target = ((length & 63) << 8) | raw[position]
            position += 1
            if end is None:
                end = position
            position = target
            continue
        if length == 0:
            return ".".join(labels).lower() + ".", end if end is not None else position
        if length > 63 or position + length > len(raw):
            raise DNSProbeError("invalid_dns_label")
        try:
            labels.append(raw[position:position + length].decode("ascii"))
        except UnicodeError:
            raise DNSProbeError("invalid_dns_label") from None
        position += length


def parse_response(raw, ident, name, qtype):
    if not 12 <= len(raw) <= 8192:
        raise DNSProbeError("invalid_dns_packet")
    actual, flags, questions, count, _, _ = struct.unpack("!HHHHHH", raw[:12])
    if actual != ident or not flags & 0x8000 or flags & 0x7800 or questions != 1:
        raise DNSProbeError("dns_response_mismatch")
    question, position = read_name(raw, 12)
    if position + 4 > len(raw):
        raise DNSProbeError("invalid_dns_question")
    actual_type, klass = struct.unpack("!HH", raw[position:position + 4])
    position += 4
    if question != name + "." or actual_type != qtype or klass != 1:
        raise DNSProbeError("dns_question_mismatch")
    result = {"status": {0: "NOERROR", 1: "FORMERR", 2: "SERVFAIL", 3: "NXDOMAIN", 5: "REFUSED"}.get(flags & 15, str(flags & 15)),
              "truncated": bool(flags & 0x200), "answers": []}
    if count > 128:
        raise DNSProbeError("dns_answer_budget")
    for _ in range(count):
        owner, position = read_name(raw, position)
        if position + 10 > len(raw):
            raise DNSProbeError("invalid_dns_answer")
        typ, klass, ttl, length = struct.unpack("!HHIH", raw[position:position + 10])
        position += 10
        end = position + length
        if end > len(raw):
            raise DNSProbeError("invalid_dns_answer")
        value = None
        if klass == 1 and typ in (1, 28):
            if length != (4 if typ == 1 else 16):
                raise DNSProbeError("invalid_dns_address")
            value = socket.inet_ntop(socket.AF_INET if typ == 1 else socket.AF_INET6, raw[position:end])
        elif klass == 1 and typ == 5:
            value, consumed = read_name(raw, position)
            if consumed != end:
                raise DNSProbeError("invalid_dns_cname")
        if value is not None:
            result["answers"].append({"name": owner, "type": {1: "A", 28: "AAAA", 5: "CNAME"}[typ], "ttl_seconds": ttl, "value": value})
        position = end
    return result


def query(server, source, name, typename, timeout):
    start, ident = time.monotonic(), secrets.randbits(16)
    result = {"name": name, "type": typename, "server": server}
    try:
        family = socket.AF_INET6 if ipaddress.ip_address(server.split("%", 1)[0]).version == 6 else socket.AF_INET
        endpoint = socket.getaddrinfo(server, 53, family, socket.SOCK_DGRAM, 0, socket.AI_NUMERICHOST)[0][4]
        with socket.socket(family, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout)
            if source:
                bind = socket.getaddrinfo(source, 0, family, socket.SOCK_DGRAM, 0, socket.AI_NUMERICHOST)[0][4]
                sock.bind(bind)
            sock.connect(endpoint)
            sock.send(make_query(name, TYPES[typename], ident))
            result["source_ip"] = sock.getsockname()[0]
            result.update(parse_response(sock.recv(8193), ident, name, TYPES[typename]))
    except DNSProbeError as error:
        result["error_code"] = str(error)
    except (OSError, ValueError):
        result["error_code"] = "dns_transport_failed"
    result["elapsed_ms"] = round((time.monotonic() - start) * 1000)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--server", required=True, type=ip_literal)
    parser.add_argument("--source", type=ip_literal)
    parser.add_argument("--name", action="append", required=True, type=domain)
    parser.add_argument("--type", choices=TYPES, action="append", dest="types")
    parser.add_argument("--timeout", type=float, default=2)
    args = parser.parse_args(argv)
    names, types = list(dict.fromkeys(args.name)), list(dict.fromkeys(args.types or ["A"]))
    if len(names) > 8 or not 0.1 <= args.timeout <= 5:
        parser.error("at most eight names and timeout from 0.1 to 5 seconds required")
    if args.source and ipaddress.ip_address(args.source.split("%", 1)[0]).version != ipaddress.ip_address(args.server.split("%", 1)[0]).version:
        parser.error("source and DNS server address families must match")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(query, args.server, args.source, name, typ, args.timeout) for name in names for typ in types]
        results = [job.result() for job in jobs]
    print(json.dumps({"observed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "queries": results}))
    return 1 if any(row.get("error_code") or row.get("truncated") for row in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
