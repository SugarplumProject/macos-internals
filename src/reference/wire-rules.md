# Wire rules

These hold for every routine, and the entries do not repeat them. The code is [`message`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_base/message/index.html) and [`body`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_base/body/index.html).

## Ports and ids

An id belongs to a subsystem, and each subsystem is served on one port. [`20G1443.tsv`](https://github.com/SugarplumProject/skylight-protocol/blob/main/20G1443.tsv) lists all 660 routines with their ids, sizes and whether they are complex, and [Routines by id](routines-by-id.md) shows them.

| Subsystem | Ids | Port |
| --- | --- | --- |
| `CGXRendezvous` | 29000–29034 | service, `com.apple.windowserver.active`; also accepted on the session port |
| `CGXServices` | 29200–29733 | connection, one per `NewConnectionPort` |
| `CGXWindowServer` | 29800–29863 | session, from `GetSessionPort` |
| `WSXServicesRelocated` | 30000–30028 | connection |
| `WSXServerRelocated` | 32000–32007 | session |
| `CGYEventTap`, `CGYSpinControl` | 1–2 each | callbacks into a client; both use the same ids, so only the port tells them apart [binary] |

The port is [mac] for the routines in the recordings and [inferred] for the others. Requests on a connection port do not name the connection: the port does.

## Message layout

All integers are little-endian. Offsets are from the start of the message. [mac]

| Offset | Type | Meaning |
| --- | --- | --- |
| 0 | u32 | header bits; `0x80000000` marks a complex message, which has descriptors. The rest is in [Replies and errors](#replies-and-errors) |
| 4 | u32 | size, without the trailer |
| 8 | u32 | remote port: as the server receives it, the port to reply to |
| 12 | u32 | local port: as the server receives it, the port the message arrived on |
| 16 | u32 | voucher, 0 in every request |
| 20 | i32 | id; a reply's id is the request's plus 100 |
| 24 | | simple message: NDR record (8 bytes), then the arguments from 32 |
| 24 | u32 | complex message: number of descriptors. They start at 28, then come the NDR record and the arguments |

The NDR record is `00 00 00 00 01 00 00 00`. A message with no arguments ends without one: a bare request is 24 bytes, and a reply with one port and nothing else is 40.

An inline string is an offset word, a length that counts the NUL, and the bytes padded to 4. The length is at most 128 (`NewConnectionPort`: 1024). The string must have a NUL and ends at the first one, and the offset word is never read. A request with a string or an array is exactly as long as its fields. The stub answers -304 to anything else. [binary] The stub also takes a NUL from the fields after the string; our server does not.

| Descriptor | Size | Fields |
| --- | --- | --- |
| port | 12 | name @0, padding @4, disposition (`u8`) @10, kind 0 (`u8`) @11 |
| ool, out-of-line memory | 16 | address (`u64`) @0, deallocate (`u8`) @8, copy option (`u8`) @9, padding @10, kind 1 (`u8`) @11, size @12 |

Port dispositions are 17 `MOVE_SEND`, 19 `COPY_SEND` and 20 `MAKE_SEND`. They say what the sender does with its right. The kernel turns each of the three into 17 on the way, so a send right arrives as 17 however it was sent. [public] The entries give what arrives for a request and what is sent for a reply.

Out-of-line memory is sent with copy option 1 (virtual copy). An empty region arrives with address 0 and size 0. [mac] A sender may put another address there: the empty replies of [GetPortStreamOutofline](events/receiving.md#getportstreamoutofline) have one. [mac]

588 of the 660 routines take a request of exactly one size, and 72 take a string or an array and accept a range. 124 take only a complex message. The TSV has the sizes. [binary]

A request with descriptors is refused by these rules. All 29 typed routines that take descriptors follow them. We compared the order in 28 of them, and 23 use this one. [binary]

1. -304 if the message is not complex, has another number of descriptors than the routine takes, or has the wrong size.
2. -300 if a descriptor is of another kind: not `ool`, or not a port that arrives as `MOVE_SEND`.
3. -300 if the size of an `ool` is not the count in the body. The count is in bytes, except for [CopySpacesForWindows](displays-and-spaces/spaces.md#copyspacesforwindows) and [ReassociateWindowsSpacesByGeometry](displays-and-spaces/spaces.md#reassociatewindowsspacesbygeometry) (windows of 4 bytes), [AddWindowsToSpaces](displays-and-spaces/spaces.md#addwindowstospaces) (the same, and Spaces of 8 bytes), [ShowSpaces](displays-and-spaces/spaces.md#showspaces), [CopyWindowsWithOptionsAndTags](windows/ordering.md#copywindowswithoptionsandtags) (Spaces of 8 bytes), [SetMenuBars](displays-and-spaces/menu-bar.md#setmenubars) (bars of 116 bytes) and [RegisterCursorImages](events/cursors.md#registercursorimages) (pixels of 4 bytes). Those seven divide the size and drop the remainder, so the bytes left over are ignored; our server refuses them for `SetMenuBars`.

The other five are the ones whose size varies: [NewConnectionPort](connections/handshake.md#newconnectionport), [SetWindowProperty](windows/attributes.md#setwindowproperty), [SetConnectionProperty](connections/state.md#setconnectionproperty), [RegisterCursorImages](events/cursors.md#registercursorimages) and [TransactionCommitAsync](windows/ordering.md#transactioncommitasync). They check the smallest and largest size first and the number of descriptors with it (-304), then the kind of the descriptor (-300), and only then that the size is exactly what the lengths in the message add up to (-304). A string without a NUL is found last (-304). [binary]

What the region holds is checked after that, and the error for it varies.

## Replies and errors

- A **one-way** request has no reply port (header bits `0x1100`). A request that wants a reply has `0x1112`. A complex one has `0x80000000` as well: `0x80001100` or `0x80001112`. The same routine always did the same. [mac] A request that wants a reply always gets one: no stub returns `MIG_NO_REPLY`. [binary]
- The error reply is 36 bytes: header, NDR record, and the code at 32. [mac]

| Code | Name | When |
| --- | --- | --- |
| 0 | success | |
| -300 | `MIG_TYPE_ERROR` | a descriptor of the wrong kind, disposition or size [binary] |
| -303 | `MIG_BAD_ID` | no such routine; also what our server says for an untyped one |
| -304 | `MIG_BAD_ARGUMENTS` | wrong size or shape [binary]; in our server also a request the sender may not make |
| -308 | `MIG_SERVER_DIED` | the server dropped the reply port without a reply: the kernel sends the client a notification with id 71, and the client makes this code from it [binary]; our relay sends it when it cannot reach the server |
| 1000 | `kCGErrorFailure` | for example, a window that does not exist [mac] |
| 1001 | `kCGErrorIllegalArgument` | for example, an unknown backing type [binary] |
| 1002 | `kCGErrorInvalidConnection` | for example, a connection that does not exist [binary] |
| 1004 | `kCGErrorCannotComplete` | [BindSurface](windows/surfaces.md#bindsurface) for a window of the wrong type [binary] |
| 1007 | `kCGErrorRangeCheck` | for example, a hot key id that is too high, or one that is not registered [binary] |
| 1008 | `kCGErrorTypeCheck` | for example, a structural region of an unknown type [binary] |
| 1010 | `kCGErrorInvalidOperation` | for example, a Space that does not exist [binary] |
| 1011 | `kCGErrorNoneAvailable` | a special key that another process has [binary] |
| 1014 | not in Apple's headers | [SetEventCapture](events/choosing.md#seteventcapture) while another connection has a capture that shuts others out [binary] |
| -600 | `procNotFound` | for example, an app that cannot be asked to hide [binary]; in our server also an unknown process |
| -50 | `paramErr` | for example, a process that is registered already [binary]; in our server also a process of another connection |
| -108 | `memFullErr` | [CreateApplication](connections/processes.md#createapplication) for the serial number 0:0 [binary] |
