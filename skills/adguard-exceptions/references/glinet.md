# GL.iNet reservation and identity checks

Prefer an already authenticated GL.iNet Admin Panel. Its session and AdGuard's session are separate; do not assume their cookies/tokens are interchangeable. Keep session material in the browser. Existing credential helpers are an optional authorized fallback, never a reason to print values or put secrets in command arguments.

The normal GL.iNet UI RPC module has exposed this read-only static-binding operation:

```text
object: lan
method: get_static_bind_list
arguments: {}
```

An existing helper may expose `call lan get_static_bind_list '{}'`. Verify the current firmware/UI module and reuse its existing authenticated session; do not perform a fresh login merely to repeat a read the UI can make.

Match the requested device's actual MAC and IPv4 to a static reservation. A client/ARP entry or current DHCP lease proves current observation, not a reservation. Resolve an absent/conflicting reservation within the user's authorized scope before promising a lasting IP exception. Do not restart networking or renew other clients' leases for this check.

AdGuard may be direct or reverse-proxied; its internal DNS listener can differ from LAN DNS. Verify the target's real resolver and query-log source. If NAT collapses devices into a shared/loopback identity, stop; no gateway or subnet-wide exception belongs in a single-device task.

Record only IPv6 addresses actually assigned to the target, including temporary/deprecated flags and lifetimes. A stable interface identifier does not guarantee a stable router prefix. Test IPv6-sourced DNS only if an actual advertised/on-link DNS endpoint is confirmed; never guess one or substitute an internal loopback listener.
