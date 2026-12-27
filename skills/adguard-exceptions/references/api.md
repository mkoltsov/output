# AdGuard Home API reference

Use authenticated `GET /control/status` to discover the installed `version`, actual DNS listeners and protection state. `/version.json` concerns available updates, not the installed version. Check the normal UI's real API origin/base and matching version schema. The following is a compact v0.107.56-compatible projection; never assume it applies unchanged to a different live version.

Prefer the existing authenticated browser UI and its ordinary same-origin requests. Keep session material inside that browser; never export, log, print, persist or copy it into artifacts or command arguments. Do not guess credentials or repeatedly retry login.

## Read-only discovery

Paths below are relative to the live `/control` base.

| Method/path | Relevant information |
| --- | --- |
| `GET /status` | Installed version, DNS listeners, global protection |
| `GET /clients` | Persistent `clients` and runtime `auto_clients` |
| `GET /dhcp/status` | Whether AdGuard itself supplies DHCP |
| `GET /filtering/status` | Filter state and `user_rules` |
| `GET /blocked_services/get` | Global blocked services and schedule |
| `GET /querylog?search=CLIENT_IP&limit=20` | Fresh target `client`, `client_info.name`, question, reason, status |

Read parental, safebrowsing and safesearch status where relevant. Responses and logs are private. Runtime names/counters can change normally; compare persistent configuration rather than volatile observations.

## Client request shapes

`POST /clients/add` accepts a Client object. `POST /clients/update` uses the current name outside `data`:

```json
{"name":"Existing client name","data":{"name":"Existing client name","ids":["192.0.2.44"]}}
```

Before updating an existing record, prove every current identifier belongs exclusively to the target. Stop updates to shared/group/prefix records and coordinate an authorized target-owned split; never disable protections for preserved peer identifiers. Unresolved ownership is a blocker.

Build update `data` from current supported **editable** fields, then patch only the authorized settings. Never copy runtime/read-only fields or replace unrelated settings with empty defaults. Inspect the live schema before sending unknown fields.

For a full-device override, merge this projection into the request data. Addresses are documentation examples: replace them with verified target identities and omit IPv6 unless ownership/stability is established.

```json
{
  "name":"Example device",
  "ids":["192.0.2.44","2001:db8::44"],
  "use_global_settings":false,
  "filtering_enabled":false,
  "parental_enabled":false,
  "safebrowsing_enabled":false,
  "safesearch_enabled":false,
  "safe_search":{
    "enabled":false,
    "bing":false,
    "duckduckgo":false,
    "ecosia":false,
    "google":false,
    "pixabay":false,
    "yandex":false,
    "youtube":false
  },
  "use_global_blocked_services":false,
  "blocked_services":[]
}
```

In this example version, `safesearch_enabled` is deprecated and `safe_search` is structured. Send only fields supported by the installed version and verify effective readback. Blocked-services inheritance is separate from `use_global_settings`. Preserve unrelated `upstreams`, cache fields, `tags`, `ignore_querylog`, `ignore_statistics` and existing `blocked_services_schedule`.

Identifiers can include IPs, MACs, prefixes and protocol ClientIDs, but this single-device workflow avoids broad prefixes. AdGuard MAC matching depends on AdGuard DHCP; a MAC reservation on a different DHCP server is insufficient.

## Selected-domain exceptions

For one exact IP, allowing a domain **and its subdomains**:

```text
@@||example.org^$client=192.0.2.44
```

For a manually configured persistent client's **name**:

```text
@@||example.org^$client='Example device'
```

The modifier uses persistent names, not protocol ClientID strings. Escape special characters according to the official syntax. Do not silently broaden an exact-host request to subdomains; validate an exact-host pattern with the current engine when that is the requested scope.

`POST /filtering/set_rules` takes `{"rules":["..."]}` and replaces the custom-rule list. Read `user_rules`, preserve its order/comments and every existing line, append only missing scoped rules, compare a fresh read with the snapshot immediately before the one write, then verify the entire expected list afterward. This is an optimistic client-side check, not atomic server-side CAS. If writers cannot be coordinated, stop rather than risk losing their edits.

A host-only filtering check without client context does not prove a client-scoped rule. Use a fresh query from the target plus its query-log reason. If a scoped rule cannot override a separate blocking feature, explain the limit; do not expand a domain request into an entire service/device bypass without authorization.

## Acknowledgement and rollback

Require exact readback and peer/global preservation after HTTP success. A missing or unknown acknowledgement is not permission to resend add/update/list replacement. Reconcile current state first. Rollback also requires a fresh match to recorded post-change state and must preserve unrelated changes.

## Primary references

- [Version-pinned AdGuard Home API schema](https://github.com/AdguardTeam/AdGuardHome/blob/v0.107.56/openapi/openapi.yaml)
- [Official DNS filtering syntax and client modifier](https://adguard-dns.io/kb/general/dns-filtering-syntax/#client)
- [AdGuard Home client configuration](https://adguard-dns.io/kb/adguard-home/clients/)
