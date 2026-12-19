# Turn the Pi and Linksys into things you would actually use

Reuse scenarios checked 19 December 2026. Hardware: Raspberry Pi 400 and Linksys WRT1900AC v1 with OpenWrt. These are proposed builds using existing equipment, not a shopping list. Software presence and hardware controls were inspected read-only; the proposed appliances have not been configured or tested end to end. Private device identities, addresses, media, credentials and raw logs are omitted.

## My pick: one Pi with three useful modes

Make the Pi a **projector companion** with a small launcher: **Workout**, **Games**, and **AI status**. Keep the main GPU computer doing generation and the home server storing the library. The Pi supplies a separate screen, keyboard and room-friendly interface. This creates a useful physical appliance rather than another backend service.

The Linksys can be optional. Its most distinctive small reuse is a **physical scene button and status indicator**: the WPS button can request an action, and an unused LED can indicate a result. When travelling or operating without Internet, it can instead provide a private local Wi-Fi network for the Pi and personal devices.

The Pi 400 is already a computer built into a keyboard, with HDMI outputs, Wi-Fi and Bluetooth. Its physical keyboard/display role is a stronger reason to use it than duplicating a server elsewhere in the house. It needs an already-owned display and compatible micro-HDMI cable for the screen-based scenarios. [Official Pi 400 description](https://www.raspberrypi.com/products/raspberry-pi-400/)

## Compare the builds

| Build | Hardware reused | What you gain personally | Setup effort | Extra item needed only if not already owned |
|---|---|---|---|---|
| Projector workout/movie companion | Pi | Favourite videos ready at a second screen; main TV device stays in place | Low–medium | Display/projector and micro-HDMI cable |
| AI status and command console | Pi | Check long jobs and results away from the main desktop | Medium | Display/cable; phone-only interface is another option |
| Physical scene button and job indicator | Linksys, optionally Pi as controller | A real button for a routine and a glanceable signal | Medium custom integration | No extra button or LED |
| Offline media and knowledge suitcase | Both | One collection shared by phones/tablets without Internet | Medium | Sufficient existing local storage; HDMI is optional |
| Retro computer/console | Pi | A distinct entertainment appliance on the projector | Low–medium | Existing controller optional; keyboard works for suitable games |
| Movie / Workout / Good night control panel | Pi, existing server if desired | One action instead of several apps/remotes | Medium integration | Existing devices must expose their controls |
| Private room voice terminal | Pi plus existing audio hardware | Hands-free routines and timers | High / experimental | Existing USB microphone/headset and audio output |
| Familiar travel Wi-Fi with home access | Linksys; Pi optional | Devices stay together on trips while the main router remains home | Medium–high validation | Internet upstream; no extra router purchase |

Effort labels compare configuration and integration work, not promised completion times. None of these projects requires buying a new hub merely because a Pi or router is being reused.

## 1. A projector companion for workouts and films

**An ordinary evening:** turn on the projector, choose Workout, and select a favourite saved class. Pause or skip with the Pi keyboard or a phone. The Google TV device can stay connected to the other screen instead of being moved around.

**Build:** Pi HDMI → projector/TV. Kodi provides the library and favourites. At home, read the selected media from the existing server; for independent playback, copy a modest selection to existing local storage. The Linksys is not necessary for ordinary home playback.

**Why this is more useful than installing another media server:** the Pi is the player at a second physical screen. The existing server remains the storage backend. If that second location already has an equally convenient player, this project adds little.

Kodi supports network/local media, bookmarks and remote-control interfaces. The phone interface must be enabled and configured; HDMI-CEC works only if the particular projector/TV and connection support it. Installed software does not establish that hardware decoding, audio, CEC or every file format works on this exact setup. Test a representative video and seeking first. [Kodi package](https://packages.debian.org/trixie/kodi), [bookmarks](https://kodi.wiki/view/Bookmarks), [phone/browser control](https://kodi.wiki/view/Web_interface)

This does not repair Peloton cadence/resistance telemetry or enforce offline tablet screen time. It is an independent, convenient way to watch the workout library.

## 2. An AI companion screen and independent command station

**During a long generation:** the Pi displays a compact page showing running/queued jobs, completion or failure for tracked jobs, and links to recent outputs. Its keyboard can invoke already-validated actions. The RTX workstation continues doing all image/video generation.

**Build:** Pi browser on a TV or spare monitor → authenticated connection or tunnel → the existing workstation/server. A focused dashboard is a better starting point than assuming a large ComfyUI canvas will be comfortable on the Pi. A phone can use the same compact interface if a second display is unnecessary.

ComfyUI exposes queue, history and system-information routes suitable for a status summary. A reliable arbitrary workflow percentage or ETA is not established merely by opening a separate WebSocket; job identity and event routing must be validated. Job controls should add intended work without interrupting unrelated running jobs. [Official ComfyUI routes](https://github.com/Comfy-Org/docs/blob/main/development/comfyui-server/comms_routes.mdx)

**A second use:** when the main desktop's graphical session fails, the Pi can serve as a convenient SSH console to inspect whether the operating system and jobs still respond. This only helps while the workstation's network/kernel/SSH are alive. It is not a cure for a hard lockup or a replacement for a true hardware KVM. [Remote-access concepts](https://www.raspberrypi.com/documentation/computers/remote-access.html)

The physical payoff is independent access and a screen in another location. If an existing phone or laptop is already convenient for all of this, another dashboard is unnecessary.

## 3. Turn the Linksys itself into a scene button and status light

This is a genuinely different use of the existing router's hardware.

**Example:** press its WPS button to request the selected workout on the Pi, start a timer, or run a compatible Movie routine. An unused USB indicator can show a defined busy/done/error blink pattern. Another possible use is an AI-job completion indicator visible without opening a browser.

**Evidence:** the exact Mamba device tree defines the WPS button separately from Reset and defines individually controlled USB/eSATA LEDs. The running router exposes corresponding LED-class objects and a WPS handler. Those observations establish the hardware/software hooks, not a completed automation. Physical button-event delivery and the full action/feedback path remain untested. [Exact button definitions](https://github.com/torvalds/linux/blob/v6.12/arch/arm/boot/dts/marvell/armada-xp-linksys-mamba.dts#L175-L190), [LED definitions](https://github.com/torvalds/linux/blob/v6.12/arch/arm/boot/dts/marvell/armada-xp-linksys-mamba.dts#L132-L160)

**Build:** a deliberately remapped WPS handler sends a local authenticated request to the controller; the Pi or existing server performs the routine and returns status. The Reset/recovery function remains separate. Choose an indicator not needed for its existing function and preserve the original handler/trigger configuration.

These are fixed-colour indicators, not a programmable RGB strip. Userspace brightness and optional timer triggers provide the basic mechanism; available triggers must be checked on the installed system. [Linux LED API](https://docs.kernel.org/leds/leds-class.html)

**Worth it when:** the router is already conveniently placed and one physical routine is genuinely useful. Powering a large router solely for one tiny light is a weak trade if it otherwise has no job. It makes more sense as an extra feature of the portable box below.

## 4. A portable offline media and knowledge box using both devices

**At a holiday home or during an Internet outage:** everyone joins one familiar Wi-Fi and opens the same preloaded collection. One phone chooses music or workout videos; another browses local reference material. An optional TV/projector gets direct HDMI playback from the Pi.

<div class="diagram" aria-label="Offline media appliance"><span>Phones / tablets<br><small>ordinary local Wi-Fi</small></span><b>↔</b><span>Linksys LAN<br><small>no Internet required</small></span><b>Ethernet ↔</b><span>Pi storage + services<br><small>optional HDMI to TV</small></span></div>

**Build:** connect the Pi's Ethernet to a Linksys LAN port, give the Pi a stable local address, and configure the selected file/library services for that LAN. Copy only the wanted media before leaving. Reuse available storage; a huge home library is not assumed to fit. Current sharing bindings and client access must be checked rather than assumed to work on the portable subnet.

For reference content, Kiwix Server can serve chosen offline collections through ordinary browsers, so phones do not each need a separate copy or app. Full-size archives can be large; choose content that fits the available storage. [Official Kiwix applications](https://get.kiwix.org/en/solutions/applications/)

This build needs no WAN, VPN or hotel portal for its offline function. It does not fetch uncopied home files while offline. With one viewer, playing a local file directly is simpler. Its particular value is sharing one collection across several devices and optional HDMI playback.

Taking the Pi away also takes any remaining services on it away. Check that consequence before making it portable; do not erase its operating system just to create this appliance.

## 5. A retro computer and projector console

**A different kind of evening:** switch the Pi to Games and play a small curated collection of homebrew or otherwise authorized titles. Save progress and return to the same simple menu later. The Pi 400's keyboard already suits some retro computer games; reuse a compatible controller if one is available.

**Build:** add/configure RetroArch and suitable cores on the existing Debian system, using the same HDMI connection. Start with older 2D systems and validate controls/audio/performance. The frontend alone does not include every emulator core or game, and no universal N64/PS2 performance is promised. [Debian ARM64 package](https://packages.debian.org/trixie/retroarch), [Libretro's existing-Linux installation guidance](https://docs.libretro.com/guides/rpi/)

The Linksys is unnecessary for single-player games. It could supply an offline local network for a deliberately chosen multiplayer setup, but that is game-specific. A dedicated gaming image is an optional separate boot-medium choice later, not a reason to overwrite a service-bearing Pi now.

## 6. A household routine console using the Pi's keyboard

**Movie:** launch the appropriate media app and apply compatible lighting settings. **Workout:** open the chosen playlist and start a timer. **Good night:** stop selected playback and apply the desired lights.

The existing keyboard can be the physical control surface, with a phone page as a second interface. A home-automation backend may run on the Pi or existing server; there is no requirement to buy a new computer. Home Assistant supports ordered scripts, conditions and scenes. Its Android TV Remote integration can launch apps on supported devices that provide the required service. Projector power and arbitrary remote-control functions are separate compatibility questions. [Script building blocks](https://www.home-assistant.io/docs/automation/building-blocks/), [Android TV Remote](https://www.home-assistant.io/integrations/androidtv_remote/)

Start with one routine composed only of controls that actually work. Discovery advertisements are not proof that all functions are exposed. A Pi's Wi-Fi and Bluetooth do not give it a Zigbee radio or an infrared transmitter. An existing compatible Matter bridge may expose selected hub devices, but not every feature. [Matter bridge considerations](https://www.home-assistant.io/integrations/matter/#using-a-matter-bridge)

If existing phone scenes already do this conveniently, a Pi keyboard is useful only because its physical placement improves access.

## 7. A private voice terminal, if suitable audio hardware is already available

**With hands occupied:** ask for a timer or trigger the same proven Workout/Movie routine. The Pi is the room's microphone/audio endpoint; an existing server can handle recognition and speech generation where appropriate.

The Pi 400 has no onboard microphone. This requires an already-owned compatible USB microphone/headset and an audio output, such as existing speakers or HDMI audio. Without those, it is not a zero-purchase build.

The current Linux Voice Assistant project uses the ESPHome protocol and still describes itself as experimental. It has documented interaction limitations, so validate basic push-to-talk and the actual room noise before promising reliable far-field voice control. The older Wyoming Satellite project is deprecated; it is not the best basis for a new build. [Current project](https://github.com/OHF-Voice/linux-voice-assistant), [old project's deprecation](https://github.com/rhasspy/wyoming-satellite), [local voice architecture](https://www.home-assistant.io/voice_control/voice_remote_local_assistant/)

This is the most experimental option here. The keyboard/phone routine is a lower-effort way to prove the useful actions first.

## 8. A familiar travel network with access to home

The Linksys can be configured as a travelling wireless client/router while the primary Flint remains home. The phone and TV stick join its private LAN; an optional home VPN gives access to selected home services. This differs from the offline box because it needs a working upstream connection and a reachable home endpoint.

The specific personal benefit is keeping personal devices together where a hotel isolates its own guests. Google documents that client isolation prevents normal Cast discovery. That supports the design rationale, not a guarantee that every hotel portal or third-party TV stick works. The Linksys's wireless uplink, captive-portal handling, reconnection and actual playback still need testing. [Google Cast requirements](https://support.google.com/googlecast/answer/6104965?hl=en), [travel-hotspot workflow](https://docs.gl-inet.com/router/en/4/faq/connect_to_a_hotspot_with_captive_portal/)

It is a bulky, separately powered router. For one travelling device, a native private-access client may be simpler. Choose this only if the shared local Wi-Fi is a benefit you actually want.

## What I would build first

**Start with the projector companion, then add the compact AI-status mode.** This uses the Pi's distinctive keyboard/display capabilities and fits existing media, workouts and long GPU jobs. Add the Linksys WPS scene button only if its physical location makes it convenient. For using both devices as one self-contained appliance, choose the offline media box.

Before deployment, preserve the Pi's existing services and browser processes; installed applications do not establish that they are ready for the proposed display role. A first validation should check the chosen screen/audio path, one representative video, keyboard/phone control, and a reboot. Add one mode at a time. GPU work stays on the main workstation, and this research does not authorize interrupting its jobs.

Do not assume a free PiKVM: the Pi's HDMI sockets are outputs, and hardware KVM needs video capture plus a verified control path. Likewise, router Internet restrictions alone cannot enforce a daily allowance for offline tablet apps. Those are different problems from these reuse projects.

<p class="method">Scope: public project/hardware documentation plus read-only checks of the exact Pi and router. No new shopping, purchases, app installation, button remapping, LED changes, service restarts, firmware changes or generated-media publication formed part of this research.</p>
