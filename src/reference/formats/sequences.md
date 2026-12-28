# Connecting and drawing

How a client uses several messages together. The entries of the messages say what is in each one.

## Connecting

The calls a client makes before its first window, in their order. Every recorded launch of an app had the first eleven in this order, some with others in between. [mac]

**Get a connection**

1. [GetSessionPort](../connections/handshake.md#getsessionport), on the service port. Sent to `com.apple.windowserver.active`, which the client looks up by name. Gives the session port, which the next calls go to. [mac]
2. [GetCoreGraphicsServerVersion](../connections/handshake.md#getcoregraphicsserverversion), on the session port. Gives the server's version. [mac]
3. [GetEventShmem](../events/receiving.md#geteventshmem), on the session port. Gives the [shared pages](shared-pages.md#shared-pages) of event state. [mac]
4. [GetDisplayShmem](../displays-and-spaces/displays.md#getdisplayshmem), on the session port, only in AppKit apps. Gives the [shared pages](shared-pages.md#shared-pages) of display state. [mac]
5. [GetDisplaySystemState](../displays-and-spaces/displays.md#getdisplaysystemstate), on the session port, only in AppKit apps. Gives the displays and their modes. The client calls it again and again later. [mac]
6. [NewConnectionPort](../connections/handshake.md#newconnectionport), on the session port. Hands over the event port and gives the connection port, which almost everything after it goes to. [mac]

**Say what the client is**

7. [SetProcessNotifyInterests](../connections/processes.md#setprocessnotifyinterests), on the connection port. Names the notifications about processes that the client wants. [mac]
8. [SetConnectionNotifyInterests](../connections/state.md#setconnectionnotifyinterests), on the connection port. Names the notifications that the connection wants. The client calls it several times, each time with a longer list. [mac]
9. [PackagesEnableConnectionWindowModificationNotifications](../connections/state.md#packagesenableconnectionwindowmodificationnotifications), on the connection port. Turns on notifications about changes to its windows, by its name. [inferred]
10. [PackagesEnableConnectionOcclusionNotifications](../connections/state.md#packagesenableconnectionocclusionnotifications), on the connection port. Turns on notifications about its windows being covered, by its name. [inferred]
11. [CreateApplication](../connections/processes.md#createapplication), on the connection port. Registers the process as an app. [mac]
12. [SetFrontProcess](../connections/processes.md#setfrontprocess), on the connection port, only in an app that comes to the front. Makes the app the front one. [mac]

What Big Sur does:

- [SetProcessNotifyInterests](../connections/processes.md#setprocessnotifyinterests) was the first call on 121 of the 122 connections in the seven recordings; on the last one, [GetDevices](../events/receiving.md#getdevices) came before it. [mac]
- An app got to [CreateApplication](../connections/processes.md#createapplication) in 2 to 11 ms in most launches, and in up to 31 ms. [mac]
- A client got its connection id even when [GetEventShmem](../events/receiving.md#geteventshmem), [SetProcessNotifyInterests](../connections/processes.md#setprocessnotifyinterests) and [GetDevices](../events/receiving.md#getdevices) were refused with -303. [run]
- Helper processes connect too. The open and save panel service and the Quick Look service each made a connection of their own while TextEdit started. [mac]

## Window backing

How a client draws straight into memory that the server owns. In the recordings only menu bar windows (1280×24) do this. [mac] All four calls go to the connection port.

**Get the memory**

1. [GetWindowBackingInfo](../windows/backing.md#getwindowbackinginfo). Gives a page whose first `u32` is a generation. [binary]
2. [GetWindowBackingPort](../windows/backing.md#getwindowbackingport). Gives the pixels. [binary]

**For each drawing**, again and again

3. [SynchronizeWindowBackingStore](../windows/backing.md#synchronizewindowbackingstore). Waits until the display is done with the pixels. [binary]
4. Compare the generation, without a message. If it is not the one the client saw last, the client calls [GetWindowBackingPort](../windows/backing.md#getwindowbackingport) again. It does the same with the first word of the [CreateWindow](../windows/attributes.md#createwindow) state page. [binary]
5. Draw, without a message. The client writes the pixels itself. [binary]
6. [FlushRegion](../windows/backing.md#flushregion). Shows what the client drew. [binary]

So a server that replaces the pixels, for example on a resize, has to change the generation. [inferred]

What Big Sur does:

- Content that is drawn through a layer context does not come this way. [inferred]
- With both objects, Calculator drew into six windows of 1280×24 and flushed each once, whole. [run]
