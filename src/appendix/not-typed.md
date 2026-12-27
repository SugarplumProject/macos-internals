# Recorded but not typed

11 routines are in the four recordings of `paired`, but our server does not handle them (`unhandled`). `@` marks an offset. Everything here is [mac] unless a cell says otherwise.

| Id | Routine | Port | Samples | Request, reply (bytes) | What is known |
| --- | --- | --- | --- | --- | --- |
| 29003 | CopySessionList | service | 8 | 24, 56 | Binary plist: a list of session dictionaries, each like CopySessionClientDictionary's |
| 29320 | PostEventRecordTo | connection | 8 | 404, 36 | psn @32, byte count 360 @40, then an event in the [event stream](../reference/formats/events.md#event-stream) format @44 |
| 29340 | GetTypingFocusProcess | connection | 34 | 24, 40 | Reply: a pid @36 |
| 29459 | HWCaptureWindowListToIOSurface | connection | 44 | 80, 52 | Request: a count of 1 @64, window id @68, options 0xa00 or 0x30900 @72. Reply: one port (`MOVE_SEND`), a byte 0 @48 |
| 29464 | SetWindowLayerContext | connection | 36 | 40, one-way | Window id @32, layer context id @36. Under Darling the readback library takes this call over in the client ([why](evidence.md#layer-contexts-without-a-render-server)) |
| 29563 | CopyPackagesPersistenceDictionary | connection | 8 | 24, 56 | Reply: binary plist (`Management Data`, `Space Properties`), byte count @52 |
| 29633 | WindowSetResizeRegionShape | connection | 4 | 60, one-way | Out-of-line [region](../reference/formats/data.md#region), empty in every sample; window id @52, byte count @56 |
| 29673 | WindowQuery | connection | 16 | 48, 156 to 176 | 2 @32, 0 @36, byte count 4 @40, a packed query @44. Reply: a packed answer; neither is decoded |
| 29825 | PostFilteredEventTapData | session | 514 | 52 to 432, one-way | Sent by the recording probe's event tap. Carries an event in the [event stream](../reference/formats/events.md#event-stream) format |
| 29833 | EventTapSendDataProcessedAck | session | 1116 | 44, one-way | Tap id @40 |
| 29841 | CopyWindowDescriptionList | session | 103 | 40, 56 | 1 or 0 @32, 0 @36. Reply: binary plist, a list of dictionaries with the `kCGWindow…` keys; byte count @52 |

One more was seen only when Calculator ran on our server, and is in no recording [run]:

| Id | Routine | Request, largest reply (bytes) | What is known |
| --- | --- | --- | --- |
| 29443 | CreateLayerContext | 24, 52 | Sent only when no render server is registered. The reply has a context id and a port. [binary] The readback library takes the call over in the client ([why](evidence.md#layer-contexts-without-a-render-server)). |

And one that we only read in the binary. Nothing has been seen to call it. [binary]

| Id | Routine | What is known |
| --- | --- | --- |
| 29576 | ManagedDisplaysCopyRoleWindows | Reads back what [ManagedDisplaySetRoleWindow](../reference/displays-and-spaces/spaces.md#manageddisplaysetrolewindow) sets. Request: a property list of display identifiers, out of line (none for all displays), its byte count, and a 64-bit role, which must be 1. Reply: the window ids, out of line, one for each display that has one, and their number. A list that names no display, and any other role, is 1001 [binary] |

## Messages from the server

Besides the [wakeup](../reference/formats/events.md#wakeup), Apple's server sent two kinds of message that are not decoded here: the callbacks to the owner of an event tap (`CGYEventTap`, id 1), which was the recording's own probe, and a 36-byte message with id `0x73796e63`, which is `sync` in ASCII. [mac] What it is for is unknown. Everything else that it sent went to other services, such as IOKit.
