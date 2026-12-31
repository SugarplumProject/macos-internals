# LaunchServices

The system's list of running apps and its database of installed ones. What it has to know about the front app is in [Activation](activation.md#what-launchservices-has-to-know), and its icons are in [Icons](icons.md).

## Two daemons

- `launchservicesd` (`com.apple.coreservices.launchservicesd`) tracks running apps: ASNs, check-in, front app, menu bar owner, notifications. It links RunningBoard and nothing from SkyLight. [binary]
- `lsd` keeps the application database. Its server entry, `_LSServerMain`, lives in the shared LaunchServices image and serves `com.apple.lsd.*`. [binary]

## Commands seen

Requests to `launchservicesd` are XPC dictionaries with a numeric `command`. [run]

| Command | Meaning |
| --- | --- |
| 110 | Ask for the shared information page |
| 200 | Meta application information, such as `LSDisableAllPostLaunchBringForwardRequests` |
| 300 | Front application |
| 310 | Running application list |
| 360 | PID and bundle details |
| 410 | Register for notifications |
| 500 | Check-in [inferred] |
| 910 | An app is now in front: `asn` and `session`, from `_LSSetFrontApplication` and `_LSSetFrontApplicationLong` [binary] |

- Some replies are sent later from a global queue with `xpc_dictionary_send_reply`, so a client can block in `_RegisterApplication` if that call does nothing. [run]
- The daemon takes an audit session ID from the client's audit token and from `getaudit_addr`, and aborts when they disagree. [run]

## Shared information page (command 110)

The client, `LSSharedMemoryPage::CopyForSessionID`, wants `success` true and an `xpc_shmem` under `lsinfopage`. About 20 functions call it first. [binary]

The daemon keeps writing to its page and shares a second view of it, which it makes with `vm_remap` and can only read itself. `xpc_shmem_create` shares such a view read-only. [binary] [mac] A client asks once, keeps the page, and sees in it what the daemon writes later.

Without the page every question becomes a message. In one test of Finder's menus under Darling, Finder asked for the page 3,699 times, and 1,600 more times for what is in it (front application, application list, details of an application). With the page it asked once, and about a dozen times for the rest. [run] Upstream's Darling does not hand it over, because its `xpc_shmem_create` [insists on write access](../appendix/darling.md#libxpc). Our fork does.

| Offset | Content |
| --- | --- |
| `0x00` | Version `0x104` |
| `0x04` | Page size, at least `0xe460` |
| `0x08` | Session |
| `0x20` | Front application seed |
| `0x24` | Menu bar owner seed |
| `0x28` | Application list seed |
| `0x2c` | Pending application list seed |

A failed reply is not cached, so the client asks again on every call. Answering `success: false` makes it fall back cleanly. [binary] [run]

## Notifications

A 410 registration carries a listener endpoint, a `clientid`, a set of codes and optional `addasn`/`removeasn` filters. Each notification carries `code`, `clientid`, `session`, `when`, `affected`, `info` and a per-client `msgid`. [run] [binary]

| Code | Meaning |
| --- | --- |
| 512 / 513 | Became frontmost / lost frontmost |
| 514 | Order changed |
| 516 / 517 | Menu bar acquired / lost |

## Process death

For launches flagged `rbExitNotification`, the daemon learns of exits from [RunningBoard](runningboard.md), not from the kernel's `NOTE_EXIT`. Without that the app stays in the list. [run]

## Database (`lsd`)

- Runs as UID 0 for the system job. The store is a `CSStore` file under the `com.apple.LaunchServices.dv` directory named by `__user_local_dirname`, normally a protected vault. [binary] [run]
- It saves by replacing the file through `NSFileManager`. [run]
- `FSNode` checks sandbox read access to a bundle when registering (failure `-10659`) and metadata access when resolving a stored binding (`-43`). [run]
- The standard file types (such as `public.plain-text`) and their file extensions are declared in the `Info.plist` of `/System/Library/CoreServices/CoreTypes.bundle`, which `lsd` registers like an app. If that fails (`Error -10817 registering path …/CoreTypes.bundle`), it saves a database without them and carries on. Every type then has no extensions, and the [open panel](save-and-open-panels.md#file-types-of-the-open-panel) does not appear. With the bundle registered, the store of a prefix grew from 811,008 to 1,617,920 bytes (December 27, 2026). [run]
