# Inside the macOS Desktop

What we have learned about how macOS works while building [Sugarplum](https://github.com/SugarplumProject/sugarplum), which runs the macOS UI on Linux using [Darling](https://www.darlinghq.org/): IPC protocols, private symbol ABIs, startup order, undocumented behavior. Most of it is about Big Sur 11.7.11 (`20G1443`, Intel).

## The book

**[Read it online](https://sugarplumproject.github.io/macos-internals/).** The book is about how Mac apps talk to WindowServer. It is built with [mdBook](https://rust-lang.github.io/mdBook/) from `src/`, and every push to `main` publishes it. `just serve` opens a local copy.

| Part | Holds |
| --- | --- |
| [Guide](src/introduction.md) | How the protocol works, told as the story of writing a server. Read it in order. |
| [Reference](src/reference/overview.md) | The wire rules, the shared formats, and every routine we understand |
| [Appendices](src/appendix/evidence.md) | The evidence, what is not known yet, and [how to keep the book current](src/appendix/contributing.md) |

The facts about each routine are data in [`skylight-protocol`](https://github.com/SugarplumProject/skylight-protocol), a submodule here. The [page generator](preprocessor/definitions.py) makes the reference from them, so clone with `--recurse-submodules`, or run `git submodule update --init`.

The [notes](#notes) are not in the book yet ([SugarplumProject/sugarplum#161](https://github.com/SugarplumProject/sugarplum/issues/161)).

## Writing a note

**A new finding goes into the queue, [`notes/`](notes/README.md)**, and later from there into the book. The rules below are for the notes listed here, which stay until the book has them.

Correct a note here when something in it turns out to be wrong. Don't start new ones.

In each note:

- Name the macOS build it applies to (for example `20G1443`).
- Say how you know each fact, with a tag:
  - **[run]** observed in a run. Ours are on Darling, so a fact may not hold on real macOS.
  - **[mac]** observed on real macOS, the Big Sur reference VM (for example with DTrace or `CGWindowListCopyWindowInfo`).
  - **[binary]** read from Apple's binary.
  - **[inferred]** our conclusion, not yet checked.
- Summarize in your own words. No Apple code, disassembly or decompiler listings, raw logs or credentials.

Plans, status and gaps belong in [issues](https://github.com/SugarplumProject/sugarplum/issues).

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
| [WindowServer's Mach protocol](src/appendix/evidence.md) | Message table, connecting, and what Apple's SkyLight asks the server |
| [Mach messages](mach-messages.md) | Which out-of-line regions `mach_msg_destroy` leaves mapped |
| [Unix sockets](unix-sockets.md) | `shutdown` that does not wake a `read`, and miscounts in `/dev/fd`, both seen on the host Mac |
| [Darling gaps](darling-gaps.md) | What Apple's binaries expect and Darling lacks |

The message layouts of WindowServer's Mach protocol, routine by routine, are in the book's [reference](src/reference/overview.md).

## Issues

Issues are kept in one place, the [Sugarplum repository](https://github.com/SugarplumProject/sugarplum/issues). This repository has none of its own. In a commit message, name an issue in full: `SugarplumProject/sugarplum#128`.

## Checks

`just check` tests the page generator, builds the book, and checks the links in the files and in the book. The dev shell (`nix develop`, or direnv) has what it needs.

## License

[Mozilla Public License 2.0](LICENSE).

_Not affiliated with, authorized, sponsored or endorsed by Apple Inc. macOS is Apple's. This repository has no Apple software, code or disassembly. See [Legal](https://github.com/SugarplumProject/sugarplum/blob/main/docs/LEGAL.md)._
