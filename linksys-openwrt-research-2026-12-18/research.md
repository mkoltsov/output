# Firewall and other useful roles for a Linksys WRT1900AC v1

Research checked 18 December 2026. Exact hardware: **WRT1900AC v1 / Mamba**, not WRT1900AC v2 or WRT1900ACS. This guide describes proposed uses, not newly deployed configurations. Private addresses, credentials, device inventories and raw network logs are omitted.

## Recommendation

Keep a working Flint GL-AX1800 as the primary home router. **For a security goal, the strongest extra role is a dedicated internal firewall for an IoT, guest or lab segment.** Use a Wi-Fi uplink when no upstream cable is available; use a wired uplink when possible. If the goal is simply more coverage and ports, choose AP/switch mode instead. Bridging an AP onto the trusted LAN and routing an isolated security segment are different designs.

A second generic firewall in front of an already protected main router adds less value than controlling which home devices can reach trusted computers and services. This is a design recommendation, not a finding that any particular home device is compromised.

## Yes, it can be a firewall — placement determines what it protects

OpenWrt's standard `firewall4` generates nftables rules with stateful connection handling and zone policies. That is already a capable platform for routed IPv4/IPv6 access control; a large security add-on is not necessary for ordinary segmentation. [Official firewall4 ruleset implementation](https://github.com/openwrt/firewall4/blob/master/root/usr/share/firewall4/templates/ruleset.uc)

**Traffic must cross the Linksys for it to enforce a policy on that traffic.** Merely plugging it into the existing LAN does not give it control over other devices. Devices communicating directly on one shared LAN can bypass a router-level security boundary.

| Firewall arrangement | What it can control | Fit for this hardware and situation |
|---|---|---|
| Internal IoT / guest / lab gateway | Traffic entering or leaving a separate downstream network | Recommended security role; wireless or wired uplink |
| Primary gateway for the whole home | Internet traffic and traffic routed between its networks | Possible design, but requires changing the main topology and validating routed performance; no demonstrated advantage over the existing Flint |
| Extra routed firewall in front of Flint | Internet traffic crossing both routers | More administration and potentially double NAT; does not isolate devices that remain together behind Flint |
| Transparent inline Ethernet firewall | Selected bridged traffic crossing an inline pair of ports | Advanced experiment; requires correct bridge rules and verified packet visibility |
| Passive monitoring box | Only traffic it actually receives through a routed or mirrored observation path | Observation is not enforcement; plugging into an ordinary switch port is insufficient |

A transparent firewall deserves particular care: ordinary firewall4 rules are generated in the nftables `inet` family, while bridged Ethernet filtering has its own `bridge` family. Hardware switching can also forward packets outside the CPU's ordinary software path. Correct modules/rules, topology and offload behavior must be demonstrated before relying on an inline bridge for security. This is not the recommended first deployment. [nftables bridge filtering](https://wiki.nftables.org/wiki-nftables/index.php?title=Bridge_filtering), [Linux switchdev forwarding model](https://docs.kernel.org/networking/switchdev.html)

## A useful initial firewall policy

For a small isolated segment, use clear defaults and narrow exceptions rather than a second unrestricted LAN-to-WAN router:

| Traffic | Proposed policy |
|---|---|
| IoT / guest → trusted home networks | Deny by default, covering both IPv4 and IPv6 |
| IoT / guest → Internet | Allow the connectivity needed by those devices |
| IoT / guest → router services | Permit necessary DHCP, DNS and IPv6 control traffic; do not broadly allow management |
| IoT / guest → router web administration / SSH | Deny; manage from the intended management path |
| Trusted administrator → selected device | Permit only the required access |
| Media appliance → file server | Explicit service exception if that appliance needs local media |
| One isolated client → another on the same bridged segment | Separate decision: use validated client isolation or separate networks if required |

This table is a proposed policy, not a configuration already applied. Stateful replies must continue to work. Necessary IPv6 control traffic cannot be replaced by indiscriminate blocking. Test denied paths as well as successful Internet access.

**Preserve smart-home and media functions deliberately.** A mixed network with Matter/Thread, media receivers and file servers should not be moved behind a blanket IoT rule all at once. Matter uses IPv6 and its border routers publish discovery on the adjacent network; disabling IPv6 as a shortcut can break the intended architecture. An mDNS reflector alone is also not a complete authorization policy. Start with one simple Internet-only device and add tightly scoped exceptions for services that actually need to cross the boundary. [Google's Matter/Thread IPv6 architecture](https://developers.home.google.com/matter/primer/thread-and-ipv6?hl=en)

A firewall or DNS filter can restrict reachable networks and destinations. It is not a general antivirus engine and does not automatically inspect encrypted application content. Full IDS/IPS with large rule sets, deep inspection, databases and dashboards is a poor initial workload for 256 MB RAM and limited writable storage. Run heavier analysis on an existing server if a suitable observation path and concrete requirement exist; no IDS/IPS throughput has been measured here.

## What the hardware and current firmware can support

- The original v1 has a dual-core 1.2 GHz processor, 256 MB RAM, 128 MB physical flash, gigabit Ethernet, USB and eSATA connectivity. It remains Wi-Fi 5 hardware. [Original Linksys datasheet](https://downloads.linksys.com/downloads/datasheet/MR19065_NET_WRT_PB_14PB007_WRT1900AC-ME_UK.pdf)
- **OpenWrt 25.12.6 is currently available for this exact model.** The official selector provides both initial-install and sysupgrade images. Use the model-specific image, not one for a similarly named Linksys. [Official firmware selector](https://firmware-selector.openwrt.org/?id=linksys_wrt1900ac-v1&target=mvebu%2Fcortexa9)
- A fresh installation inspected for this research had approximately **22.7 MiB of free writable overlay**. Physical flash capacity is not the same as space available for add-on packages. Keep the service list short; use a separate server for large applications and persistent logs. This is an observed example, not a guaranteed value after configuration.
- The installed release uses `mwlwifi` revision **2025-02-06 / db97edf…** with 88W8864 firmware. This identifies the code relevant to the limitations below; newer upstream commits are not automatically part of the installed release. [Release driver definition](https://github.com/openwrt/openwrt/blob/v25.12.6/package/kernel/mwlwifi/Makefile)

## Which role is worth choosing?

| Role | Suitability | Upstream connection | Main benefit | Main limit |
|---|---|---|---|---|
| Wired AP and switch | Best for coverage and ports | Ethernet to primary LAN | More ports and coverage; same home network | Requires a cable; provides no isolation by itself |
| Routed Wi-Fi client feeding Ethernet | Best cable-free experiment | Wi-Fi station to primary AP | Connects wired devices without an upstream cable | Separate subnet; inbound sharing needs a plan |
| Isolated IoT / guest / lab router | Strong incremental use | Ethernet WAN or Wi-Fi WAN | Separate policy boundary and test environment | Must explicitly block access to trusted upstream hosts |
| Managed switch / VLAN endpoint | Good advanced wired use | Local wiring; trunk for upstream VLANs | Assign ports and SSIDs to separate networks | End-to-end VLAN configuration required |
| Dedicated VPN subnet | Useful for a concrete requirement | Working Internet uplink | Route selected devices through a tunnel | Additional packages; speed unmeasured |
| Small-network usage accounting | Useful companion to routed mode | Traffic must traverse Linksys | Byte totals for downstream devices | Does not observe unrelated home-network traffic |
| Offline lab / recovery spare | Useful immediately | None required | Test routing, DHCP and firewall changes separately | No Internet service without an uplink |
| Backup DNS / USB / Wake-on-LAN | Situational | Depends on the task | A small, specific utility | Often duplicates existing server/router functions |
| SQM / CAKE | Conditional experiment | Must sit on the affected traffic path | Reduce latency when a bottleneck is saturated | CPU capacity and benefit must be measured |

The ranking is an assessment of usefulness and complexity. It is not a measured benchmark of these configurations. Supporting implementation sources are linked in the relevant sections below.

## Layout A: useful now without an upstream cable

<div class="diagram" aria-label="Routed wireless uplink layout"><span>Primary router</span><b>5 GHz Wi-Fi →</b><span>Linksys Wi-Fi WAN<br><small>routing + firewall</small></span><b>Ethernet →</b><span>Test client or Pi</span></div>

Use **ordinary station mode**, often called a routed client or WISP arrangement. The Linksys joins the existing Wi-Fi as a client; its wired LAN uses a different subnet. Put the wireless uplink in its WAN firewall zone, and retain DHCP/DNS on the downstream LAN. An ordinary upstream Wi-Fi association does not require WDS or a special mesh configuration on the primary AP. Station operation is present in the pinned driver's [AP/STA instructions](https://github.com/kaloz/mwlwifi/blob/db97edf20fadea2617805006f5230665fadc6a8c/test/AP%2BSTA/README.txt).

Start with **5 GHz for the uplink and Ethernet for the downstream test client**. If a local wireless network is needed too, consider the other radio for that network. An AP and station on the same radio share one channel and airtime; they are not independent backhaul and client links. Do not assume a universal 50% throughput penalty or any guaranteed speed. [Pinned interface-combination definition](https://github.com/kaloz/mwlwifi/blob/db97edf20fadea2617805006f5230665fadc6a8c/core.c#L121)

**File-sharing consequence:** normal WAN firewall rules and NAT do not let upstream home-network clients initiate arbitrary connections to a server behind the Linksys. Before moving an existing Pi server, preserve its working management connection. Then choose explicit routing and firewall permissions, carefully selected forwards, or the wired AP layout instead. SMB/NFS permissions and service bindings must also allow the chosen path. A host connected simultaneously to trusted and lab networks should not become an unintended route between them.

**Discovery consequence:** `.local` names and automatic service discovery should not be assumed to cross the routed boundary. mDNS is local-link traffic; a discovery reflector, if appropriate, does not itself grant the unicast access a service needs. [RFC 6762](https://www.rfc-editor.org/rfc/rfc6762.html)

For an offline lab with the Pi connected to both routers, a simpler arrangement is to keep Internet routing on the Pi's working home-network connection and use Ethernet only for the Linksys subnet. A disconnected router must not win the Pi's default route. That arrangement does not give the Linksys an Internet uplink automatically.

## Layout B: simple AP and switch when coverage is the goal

<div class="diagram" aria-label="Wired access point layout"><span>Primary router LAN<br><small>DHCP + Internet gateway</small></span><b>Ethernet →</b><span>Linksys LAN bridge<br><small>AP + switch</small></span><b>→</b><span>Wired clients<br>Wi-Fi clients</span></div>

Connect primary **LAN to Linksys LAN** for the straightforward AP arrangement. Give the Linksys a unique management address on the main subnet. The primary router remains the DHCP server, default gateway and IPv6 router-advertisement authority. Disable the Linksys's competing DHCP/RA services on that shared LAN. Its WAN socket can stay unused or be deliberately reassigned to the bridge; it does not become a LAN port merely because DHCP is disabled. The [GL.iNet network-mode documentation](https://docs.gl-inet.com/router/en/4/interface_guide/network_mode/) describes the same core AP distinction: wired upstream, without the secondary router's NAT/DHCP role.

This is the easiest layout for ordinary file sharing, casting and discovery because clients remain on the same network. It adds coverage and ports. It does **not** create an isolated IoT segment. Additional SSIDs or a different Wi-Fi name do not, by themselves, create a firewall boundary.

Place the AP where an additional radio is useful, then measure coverage and throughput. Use channel planning rather than assuming matching the primary AP's channel is beneficial. The same SSID can be used for convenience, but clients still influence roaming decisions; matching names alone does not create a coordinated mesh.

## Layout C: a genuinely separate IoT or experiment network

Give the Linksys a distinct downstream subnet and a routed upstream connection. A wired version uses **primary LAN → Linksys WAN**; the cable-free version uses its Wi-Fi WAN. Keep the management/trusted clients separate from an IoT SSID or port where isolation is required.

The key policy is **allow required Internet access, deny access to trusted home networks, and add only specific exceptions**. Default LAN-to-WAN forwarding also allows reaching private hosts located on that upstream WAN network. A second NAT does not automatically prevent this. See the release’s [default LAN-to-WAN forwarding policy](https://github.com/openwrt/openwrt/blob/v25.12.6/package/network/config/firewall/files/firewall.config). Cover both IPv4 and IPv6; blocking only private IPv4 ranges does not isolate home devices with reachable IPv6 addresses. Device-to-device isolation within one bridged segment is another separate requirement.

For a Peloton or other appliance, this can provide a dedicated SSID, Internet schedules and restricted reachability. It cannot enforce an allowance of actual tablet use, including offline apps. That needs enforcement on the tablet.

A separate physical router is valuable for experiments and policies that should not affect the primary network. If the only requirement is an ordinary guest SSID, first consider the primary router's existing [guest-network feature](https://docs.gl-inet.com/router/en/4/interface_guide/guest_network/); another box is not automatically necessary.

## VLANs: useful, with an upstream dependency

The installed image includes DSA support for the Marvell switch. This can assign physical ports and SSIDs to different networks. A shared tagged uplink needs compatible VLAN configuration on both ends and on any intervening switch; the upstream gateway must also supply the intended routing, DHCP and firewall policies. An OpenWrt developer explains the distinction between [separate untagged ports and bridge VLAN filtering](https://lists.openwrt.org/pipermail/openwrt-devel/2022-September/039361.html).

Do not assume a newer GL.iNet VLAN-interface guide applies to every firmware/model. Its [Subnet documentation](https://docs.gl-inet.com/router/en/4/interface_guide/subnet/) is explicitly model/version dependent. Compatibility on an existing GL-AX1800 configuration needs verification before designing a trunk around it. A locally isolated lab does not require deploying a house-wide VLAN trunk first.

## Important wireless findings

**WPA3 support exists.** OpenWrt 23.05.3 explicitly added mwlwifi WPA3 support. Old statements that this family categorically cannot use WPA3 are outdated. Client interoperability and combined SSID configurations still need testing; a device that cannot join a chosen mode may need a separate compatible configuration. [Official 23.05.3 release notes](https://openwrt.org/releases/23.05/notes-23.05.3)

**Do not build the plan around stock 802.11s mesh.** The pinned driver generically advertises mesh mode, but its interface-creation code rejects mesh unless the chip is MWL8997. The WRT1900AC v1 uses 88W8864. Thus the advertised `iw` capability is not enough to establish usable mesh on this installed stack. [Exact rejection check](https://github.com/kaloz/mwlwifi/blob/db97edf20fadea2617805006f5230665fadc6a8c/mac80211.c#L188)

**Transparent WDS is unproven for the Linksys/Flint pair.** Four-address operation must work compatibly at both ends. It is not a necessary prerequisite for a routed Wi-Fi client, and it should not be promised as a ready-made bridge here. [Linux Wireless four-address documentation](https://wireless.docs.kernel.org/en/latest/en/users/documentation/iw.html#using-4-address-for-ap-and-client-mode)

**relayd is a fallback pseudo-bridge, not transparent Ethernet.** Its implementation handles IPv4, ARP, DHCP and selected broadcast behavior. Do not assume it transports general IPv6 or every discovery protocol. Prefer routing or a wired bridge when predictable server access matters. [Official relayd source](https://github.com/openwrt/relayd/blob/master/main.c)

## Lightweight add-ons that make sense

**A VPN subnet:** WireGuard plus selective routing can send chosen devices through a tunnel without altering the rest of the household. Choose this for policy separation, not an assumed speed advantage over a newer router. Validate DNS, IPv6 and tunnel-failure behavior. No WireGuard or OpenVPN speed has been measured on this device. [WireGuard package](https://github.com/openwrt/openwrt/blob/openwrt-25.12/package/network/utils/wireguard-tools/Makefile), [PBR documentation matching the current 1.2.2 package line](https://docs.mossdef.org/pbr/1.2.2/)

**Usage accounting:** `nlbwmon` can keep byte totals for devices whose traffic traverses the Linksys's tracked routing path. It reads conntrack data; a spare router plugged into the network does not thereby see all household traffic. Its protocol labels are substantially port-based, not decrypted application analysis. Keep retention modest and move longer-term analysis to a server. A mirror feed requires an appropriate capture tool; it does not automatically become nlbwmon data. [Upstream nlbwmon description](https://github.com/jow-/nlbwmon)

**DNS and small utilities:** dnsmasq is already part of normal router service. Lightweight blocklist integration may be useful, but another full filtering daemon often duplicates an existing AdGuard installation. A backup resolver is only useful if it can reach a working upstream independently of the failed resolver. Wake-on-LAN and a compatible USB printer are narrower, reasonable jobs. `p910nd` is a non-spooling print service, not a full print stack. [adblock-fast documentation](https://github.com/openwrt/packages/blob/openwrt-25.12/net/adblock-fast/README.md), [etherwake package](https://github.com/openwrt/packages/blob/openwrt-25.12/net/etherwake/Makefile), [p910nd package](https://github.com/openwrt/packages/blob/openwrt-25.12/net/p910nd/Makefile)

**SQM/CAKE:** investigate only if a loaded-latency test demonstrates a problem and the Linksys will handle that affected traffic. SQM schedules and shapes packets; it does not add bandwidth. A shaper on a small downstream segment does not control unrelated traffic through the primary router. Establish CPU headroom and achievable rate experimentally. [SQM implementation explanation](https://github.com/tohojo/sqm-scripts/blob/main/README.md)

A full NAS, containers, databases, IDS or monitoring dashboard is a poor first choice when a more capable server is already available. USB storage does not turn this processor and limited RAM into that server. Retain the router for forwarding and small network services.

## Maintenance and validation before adopting a role

The stable model profile has a **4 MiB kernel-size constraint**. The checked snapshot profile currently lacks this exact v1 model, even though stable 25.12.6 includes it. This is not a formal end-of-support announcement; it means future images must be rechecked for the exact model. Never force an incompatible image. [Stable profiles](https://downloads.openwrt.org/releases/25.12.6/targets/mvebu/cortexa9/profiles.json), [snapshot profiles](https://downloads.openwrt.org/snapshots/targets/mvebu/cortexa9/profiles.json)

Normal OpenWrt upgrades write the alternate firmware bank and switch the next boot target. A bank preserved today can be overwritten by the next upgrade. Keep recovery images and configuration backups independently, and distinguish firmware present in another bank from a recovery boot actually tested. [Release-specific Linksys upgrade code](https://github.com/openwrt/openwrt/blob/v25.12.6/target/linux/mvebu/cortexa9/base-files/lib/upgrade/linksys.sh)

Package availability in a repository is not proof of a valid installation. An earlier package-signature validation failure remains unexplained; diagnose the release/feed/key relationship before adding packages, and preserve signature verification. The basic routing/AP experiments can begin with components already in the image. Replace default administrator credentials before adding untrusted clients, and restrict management access to its intended network.

Adopt a layout only after these checks:

1. Preserve a working administration path and a configuration backup.
2. Demonstrate correct default routing, DNS and reboot recovery with one test client.
3. Measure local TCP in both directions, then routed/WAN performance where an uplink exists. A TCP test terminating on the router is not a NAT-forwarding benchmark.
4. Test actual SMB/NFS access and discovery before moving a server permanently.
5. For isolation, verify denied as well as allowed paths, including IPv6 and router management access.
6. Reboot, verify the selected role persists, then migrate additional clients.

**Practical order:** keep the main router in service; correct any dead-end default route; create a small routed test segment with a working uplink; apply and verify its firewall boundaries; move one suitable device; expand only when required local services still work. Choose wired AP/switch mode instead if transparent coverage expansion is the actual objective. Add optional services only for a demonstrated need.

<p class="method">Method: exact-model release metadata, pinned driver and upgrade source, protocol documentation, package source and read-only device inspection. Proposed wireless uplink, AP, VLAN, VPN, SQM and IoT roles were not deployed or benchmarked during this research. Some OpenWrt wiki pages were bot-blocked; accessible primary source and release metadata were used for the central conclusions.</p>
