# macOS internals notes

What we have learned about how macOS works while building [Sugarplum](https://github.com/SugarplumProject/sugarplum), which runs Mac apps on Linux: IPC protocols, private symbol ABIs, startup order, undocumented behavior. Most of it is about Big Sur 11.7.11 (`20G1443`, Intel).

## Writing a note

Add one file per topic, named after the topic (`iosurface.md`), and list it under [Notes](#notes). Extend or correct an existing note instead of starting a second one.

In each note:

- Name the macOS build it applies to (for example `20G1443`).
- Say how you know each fact, with a tag:
  - **[run]** observed in a run. Ours are on Darling, so a fact may not hold on real macOS.
  - **[mac]** observed on real macOS, the Big Sur reference VM (for example with DTrace or `CGWindowListCopyWindowInfo`).
  - **[binary]** read from Apple's binary.
  - **[inferred]** our conclusion, not yet checked.
- Summarize in your own words. No Apple code, disassembly or decompiler listings, raw logs or credentials.

Plans belong in [`ROADMAP.md`](https://github.com/SugarplumProject/sugarplum/blob/main/ROADMAP.md) and current state in [`HANDOFF.md`](https://github.com/SugarplumProject/sugarplum/blob/main/HANDOFF.md).

## Notes

| Note | Covers |
| --- | --- |
| [Dyld shared cache](dyld-shared-cache.md) | Mapping the cache, picking images, protected segments |
| [App startup](app-startup.md) | What an AppKit app needs before its first window |
| [LaunchServices](launch-services.md) | `launchservicesd`, `lsd`, front app, icons |
| [RunningBoard](runningboard.md) | XPC messages for launching and watching apps |
| [SkyLight windows](skylight-windows.md) | Windows, surfaces, layer contexts, display, Spaces |
| [Events and menus](events-and-menus.md) | Input, activation, menu bar, status items |
| [Save and open panels](save-and-open-panels.md) | Where the panels run, what they need from the system, and how a document is saved |
| [Finder and Dock](finder-and-dock.md) | Behavior specific to the two shell apps |
| [IOSurface and IOKit](iosurface-and-iokit.md) | Surface, GPU and HID user clients |
| [WindowServer](windowserver.md) | What Apple's server needs, from the spike |
| [WindowServer's Mach protocol](https://github.com/SugarplumProject/skylight-protocol/blob/main/notes.md) | Message table, connecting, and what Apple's SkyLight asks the server |
| [Mach messages](mach-messages.md) | Which out-of-line regions `mach_msg_destroy` leaves mapped |
| [Unix sockets](unix-sockets.md) | `shutdown` that does not wake a `read`, and miscounts in `/dev/fd`, both seen on the host Mac |
| [Darling gaps](darling-gaps.md) | What Apple's binaries expect and Darling lacks |

The message layouts of WindowServer's Mach protocol, routine by routine, are in the [protocol reference](https://github.com/SugarplumProject/skylight-protocol/blob/main/windowserver-mig.md).

## Issues

Issues are kept in one place, the [Sugarplum repository](https://github.com/SugarplumProject/sugarplum/issues). This repository has none of its own. In a commit message, name an issue in full: `SugarplumProject/sugarplum#128`.

## Checks

`just check` checks the links between the files. The dev shell (`nix develop`, or direnv) has what it needs.

## License

[Mozilla Public License 2.0](LICENSE).

_Not affiliated with, authorized, sponsored or endorsed by Apple Inc. macOS is Apple's. This repository has no Apple software, code or disassembly. See [Legal](https://github.com/SugarplumProject/sugarplum/blob/main/docs/LEGAL.md)._
