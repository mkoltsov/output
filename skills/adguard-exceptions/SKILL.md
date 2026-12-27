---
name: adguard-exceptions
description: Add or revise AdGuard Home exceptions for one identified device or selected domains while preserving other clients and global protection.
---

# AdGuard exceptions

Use the requested scope: a device-wide unfiltered override or selected domains for that device. Existing explicit authorization covers that change and necessary verification; do not invent another confirmation step. Clarify only missing identity, ambiguous scope or a materially broader change.

## Establish identity and DNS path

- Prefer an existing authenticated AdGuard browser session and normal UI. Same-origin UI API requests are suitable with a known live schema. Keep session material inside the existing authenticated browser; never export, log, print, persist or copy it into artifacts or command arguments. Never expose passwords.
- Discover the installed version and actual API origin/base. Read [references/api.md](references/api.md) for version-aware endpoints and payloads.
- From the target host, record its real interface addresses, MAC, DNS servers and route. Match a fresh target query to the router/AdGuard-observed source and query-log client name. A hostname or another machine's lookup is insufficient.
- Verify the router's DHCP reservation binds the target MAC to its IPv4. A current lease is not a reservation. Do not declare a lasting device exception until address ownership is stable; report a persistence gap when it is not. For GL.iNet, read [references/glinet.md](references/glinet.md).
- Use exact observed IPv4 and stable non-temporary IPv6 identifiers belonging to the target. Check temporary/deprecated flags, prefix lifetime and alternate interfaces. MAC-based AdGuard matching requires AdGuard's own DHCP server; otherwise use proven IPs or a supported, verified unique ClientID.
- Before updating an existing persistent client, verify that **every current identifier belongs exclusively to the requested device**. Stop an update to a shared/group/prefix record and coordinate a target-owned split within the authorized scope; never preserve peer identifiers and unfilter the whole record. Leave peers protected when ownership or split scope is unresolved.
- If AdGuard sees a shared NAT/router/loopback source, stop the per-device change and explain the identification problem. Never exempt loopback, a gateway, a shared proxy or a subnet to make one device work. Do not guess an IPv6 DNS endpoint.

## Preserve, apply and reconcile

1. Capture DNS results **from the target through its actual router DNS** before changing settings. Record the matching query-log reason; an empty answer alone does not prove blocking.
2. Back up the affected persistent client or custom rules, peer persistent clients and relevant global settings in an owned private directory (0700), files 0600. Exclude authentication material. Keep live backups and logs out of publishable skill/repository copies.
3. Re-read immediately before writing and compare affected configuration to the snapshot. Rebase on drift. Coordinate competing writers: the documented API does not provide atomic compare-and-swap protection.
4. Apply only the authorized mode:
   - **Whole device:** add one persistent client or update its existing record. Set `use_global_settings=false`; client filtering, parental, safebrowsing and safesearch off; `use_global_blocked_services=false`; `blocked_services=[]`. Use the live version's `safe_search` fields. Preserve existing identifiers and unrelated upstream, cache, schedule, logging, statistics and tag settings.
   - **Selected domains:** retain the device's other protections. Add only client-scoped exceptions matching the requested hostname/domain scope. Preserve all existing rules; never send only the new lines to a whole-list replacement endpoint. The API reference explains client names and subdomain scope.
5. On timeout, disconnect or ambiguous acknowledgement, mark the mutation unknown and **do not automatically resend**. Read back the exact target first and distinguish absent, fully applied and conflicting state. Stop on a known rejection rather than retrying indefinitely.
6. Read back immediately: intended target fields must match, peers and relevant globals must remain unchanged. Stop and report unexpected drift. Never globally disable protection, change upstream/network policy, restart networking, clear global caches or add an unscoped allow rule for this task.

An access-control deny or rewrite may require separate diagnosis. Populating an empty global `allowed_clients` list with one device can deny other clients; do not use it as an exception mechanism.

## Verify and report

- Repeat the same A queries and relevant AAAA queries from the target through the same real resolver. Record RCODE, answers, TTL and source. Allow a short blocking TTL to expire; do not clear global caches. Confirm query-log source/name and the absence of the requested blocking reason.
- Compare peers/globals again. For a domain-only exception, confirm an unrelated existing protection remains, using configuration and an appropriate already-known test.
- A normal certificate-verified HTTPS request using system DNS establishes practical reachability. Redirects, login gates and platform challenges are distinct from DNS blocking. DNS/TLS success does not establish account access, copyright permission or publishing eligibility.
- Report the change, verified identities, reservation/IPv6 limitations, before/after evidence and private backup location. Do not claim untested blocking classes or address families are cleared.
- Roll back only the owned change when fresh state still matches the recorded post-change state. Preserve concurrent edits; never blindly restore a stale whole-config backup.

### Read-only DNS helper

Run on the actual target. Replace the uppercase metavariables with verified values:

```sh
python3 scripts/dns_probe.py --server DNS_SERVER --source CLIENT_SOURCE_IP --name example.org --type A --type AAAA
```

The dependency-free helper makes bounded UDP queries without retries, authentication or configuration writes. Its JSON may contain private addresses/domains: save privately and review before sharing. Truncation and transport errors require further verification. It does not label answers as an AdGuard policy decision.

Offline helper validation:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py'
```
