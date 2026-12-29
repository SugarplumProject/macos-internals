# Evidence and working notes

How we found out what the [reference](../reference/overview.md) says, what happened when Apple's own client met our server, and two subjects that need more room than an entry has. A fact about one message is in its entry and not here.

## Where the facts come from

- **The recordings.** A DTrace script, [`ws-mig.d`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/ws-mig.d), ran beside Apple's WindowServer in the Big Sur reference VM (`GPU=off`) and saved its messages. [Samples and words](../reference/reading.md#samples-and-words) names the recordings.
- **What they miss.** The probe never sees the reply of two stubs, `SetProcessNotifyInterests` and `AppShowHideOp`, and then loses the next request on that thread, about 50 in each run. So every sample count is a lower bound. Both routines do reply: a client that gets none waits forever. **[run]** A request on the session port does not say which client sent it, so those are counted for all clients together.
- **Apple's binary.** The server's side is MIG code inside SkyLight. Seven subsystem tables list the stubs, which are local functions named `_X` and the routine. **[binary]** [`skylight-mig-table.py`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/tools/skylight-mig-table.py) reads [`20G1443.tsv`](https://github.com/SugarplumProject/skylight-protocol/blob/main/20G1443.tsv) from them.
- **How the two agree.** All 6,026 pairs of request and reply in the first recording have the ids, sizes and complex flags of the table. **[mac]** In `skylight-protocol`, `just verify` reads every recorded message of every typed routine by its definition, and [a test](https://github.com/SugarplumProject/rust/blob/main/crates/skylight-protocol/meta/tests/recordings.rs) decodes and encodes them with our code.
- **The event stream** was worked out with [`event-stream.py`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/event-stream.py). A test encodes one whole recording again, byte for byte.

## How much of it an app uses

All processes of the first recording together called 154 of the 660 routines. Calculator used 91 on its connection, 79 of them in the first second. TextEdit used 113, and among them every one that Calculator used. Most calls are small: 72 of 89 had simple requests of at most 132 bytes. **[mac]**

## Under Darling, against our server

Two runs on December 21, 2026, with Apple's SkyLight and our server behind the [relay](https://sugarplumproject.github.io/rust/macos/sugarplum_mach_relay/relay/index.html). The guide tells both as a story, from [The app that says nothing](../guide/the-app-that-says-nothing.md) on.

### A small client

A program without AppKit that calls `SLSMainConnectionID`.

- It sent `GetSessionPort`, `GetCoreGraphicsServerVersion`, `GetEventShmem`, `NewConnectionPort`, `SetProcessNotifyInterests` and `GetDevices`. **[run]**
- It got a connection id although three of them were answered with `MIG_BAD_ID`: `GetEventShmem`, `SetProcessNotifyInterests` and `GetDevices`. **[run]** So none of the three is needed just to connect.
- It needed no login session, audit session or entitlement first. **[run]** So the session that our first tests had to create was a demand of Apple's server, not of the client. **[inferred]**
- When it exits, its send right goes and a no-senders notification reaches the relay. **[run]** To arm one on a port that has no senders yet, ask with a sync value one above the current make-send count; with 0 it fires at once. **[mac]** (Seen in an offline test on a newer Mac, not on Big Sur.)

### Calculator under Darling, up to its first window

- AppKit registers with `launchservicesd` before it touches WindowServer: with no `launchservicesd` the app waits in `_LSApplicationCheckIn` and sends nothing. **[run]**
- It then made the calls of [Connecting](../reference/formats/sequences.md#connecting) in the same order as on Big Sur, and went on to `CreateWindow` with every shared page zeroed. **[run]**
- With an empty display state it asked for the state 16 times. With the recorded one it took one full reply and 45 unchanged ones. **[run]**
- `AppShowHideOp` and `SetSymbolicHotKeyWithOption` got `MIG_BAD_ID` and the app went on. **[run]** Big Sur's Calculator makes both calls too. **[mac]**
- Allocating zero bytes fails under Darling, though not on macOS, so a relay cannot make an empty out-of-line region that way. **[run]**
- The relay can pass a memory entry to the client, and both see the same pages. Since the Darling of December 2026, the pages can also be a host file that a Linux process maps ([What Darling lacks](darling.md#kernel)). **[run]**

## Layer contexts without a render server

- QuartzCore decides once per process how a `CAContext` reaches the server. It first calls `CGSCreateLayerContext` with null out-pointers as a probe; Apple's SkyLight answers that locally, and QuartzCore then tries the render server, `com.apple.CARenderServer`. **[binary]**
- On Big Sur that succeeds, so `CreateLayerContext` never reaches WindowServer: it is in none of the seven recordings, with or without `-NSWindowHostsLayersInWindowServer NO`. **[mac]**
- With no render server registered, QuartzCore falls back to the real `CreateLayerContext` request, whose reply carries a context id and a port it will commit transactions to. **[binary]** Calculator under Darling made that call right after `SetWindowOpaqueShape`, got an error, and crashed, which closed its connection 0.25 s after the refusal: `Assertion failed: (context != nil), function -[NSCGSWindow _updateLayer]`, in AppKit. **[run]**
- With Apple's own render server registered by a program of ours, Calculator under Darling connects to it, never sends `CreateLayerContext`, and names the context of each window with [SetWindowLayerContext](../reference/windows/surfaces.md#setwindowlayercontext). The program draws the contexts and gives WindowServer the frames ([issue 253](https://github.com/SugarplumProject/sugarplum/issues/253)). **[run]**
- That is off by default until it works for all apps ([goal 28](https://github.com/SugarplumProject/sugarplum/issues/102)). Until then the [readback library](https://sugarplumproject.github.io/rust/macos/sugarplum_layer_readback/index.html) takes the calls over in the app: it fails the probe so QuartzCore stays local, hands out a context id itself, and reads the layer tree back in software. **[inferred]**

## Key characters

How Big Sur's WindowServer fills fields 76 to 82 of a key down or key up, from its SkyLight. **[binary]** unless marked otherwise.

- **One table per session.** `SetKeyTranslationTable` carries a `uchr` keyboard layout, the format `UCKeyTranslate` reads. The server keeps the latest one for the whole session, whichever client sent it; an empty one clears it. The first table it ever got also stays as a default for when the session has none. In each of the four recorded runs the app that launches first sends it twice, the second time when it becomes active again **[mac]**, so clients probably send it on activation **[inferred]**.
- **When.** Once per key event, after the target app is chosen and before delivery. An event that already carries characters, such as one posted with `CGEventPost`, is not translated again: the poster's SkyLight did it with the same code. So the 72 recorded key events show this translation, with the poster's table.
- **The fields.**

  | Field | Holds |
  | --- | --- |
  | 76 | 252 when 77 and 78 came from the table or the special keys |
  | 77 | the character with all modifiers |
  | 78 | the character with only Shift and Caps Lock |
  | 80 | flags: 2 = 77 and 78 are set, 8 = the string is set, 32 = the built-in US map was used |
  | 81 | the dead-key state after this key: the low half is what the next press starts from, the high half what this one started from |
  | 82 | the string the key types, up to 20 UTF-16 units; its count is the length |

  76, 77 and 78 are 16-bit values. 78 is sign-extended when it is sent, so an arrow key's 0xf700 becomes 0xfffff700, and 77 is not.
- **77 and 78** are translated without dead keys, so a dead key gives its own character. The string in 82 is translated with them, and the pending dead key is kept for the session, not per app. Releasing the dead key ends its wait, so 82 holds a composed character only if the next key goes down first; otherwise the release carries the accent. Apps do not depend on it: they [translate again themselves](../desktop/events.md#event-fields-on-delivery).
- **Special keys** get fixed values in 77 and 78 whatever the table says: backspace 127, and the function, arrow and navigation keys AppKit's 0xf700 to 0xf746. All but backspace also get the Fn flag (0x800000) in field 59. Backspace is why 77 and 82 can differ: the recorded events have 127 and 8. **[mac]**
- **Fixups, in 77 only.** Shift-Tab gives 25. With Control held, a letter or one of space, `-`, `[`, `\`, `]`, `_`, `{`, `|`, `}` keeps only its low five bits. Separately, with Command held Caps Lock is ignored in all three.
- **Keys that type several characters** leave 76, 77 and 78 at 0, and 80 is 8 alone.
- **Keyboard types.** `UCKeyTranslate` turns types 31 to 193 into 204 (ANSI), 205 (ISO) or 206 (JIS), in turn, before it looks for the layout's entry.
- **A bad table** is dropped at the first key that fails with it, and the default is tried. With no table at all the server falls back to a built-in US map and sends no string.
