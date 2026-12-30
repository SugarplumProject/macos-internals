# Apple's WindowServer

What Apple's own server needs to run. We tried to start it on Darling and stopped ([SugarplumProject/sugarplum#41](https://github.com/SugarplumProject/sugarplum/issues/41)). All of those runs used fake services, so this is the least that the server needs, not all of it.

## Structure

- The `WindowServer` binary is a small launcher that links SkyLight and calls `_SLXServer`. The server is inside SkyLight. [binary]
- It accepts `-daemon` and `-virtualonly`. [run]
- Startup reaches `SLXServer`, then `server_loop` and `CGXRunOneServicesPass`. [run]
- It applies a sandbox profile named `com.apple.WindowServer` and needs a user cache directory. [run]

## Without a GPU

- With no Metal device, it activates its software compositor, `CompositorSW`. [run]
- `-virtualonly` gave a 1280×1024 virtual display with no framebuffer. [run]
- Its speed was not measured.

## Services

- Registers: `com.apple.windowserver`, `com.apple.windowserver.active`, `com.apple.CARenderServer`, `com.apple.CoreDisplay.master`, `com.apple.CoreDisplay.Notification`, `com.apple.VirtualDisplay`. [run]
- Looks up: `launchservicesd`, `coreservicesd`, `DiskArbitration`, `iohideventsystem`, `iokit.powerdxpc`, `colorsync.displayservices`, `tccd.system`, `bsd.dirhelper`, `opendirectoryd`. It got far without several of these. [run]
- IOKit classes it asks for: `AppleGPUWrangler`, `AppleGraphicsControl`, `AppleGraphicsDeviceControl`, `IOAccelerator`, `IOFramebuffer`, `IOHIDDevice`, `IOHIDSystem`, `IOPlatformExpertDevice`, `IOResources`, `IOSurfaceRoot`. [run]
- Entitlements it checks include `com.apple.private.sessionmanager` and `com.apple.private.SkyLight.event.monitor`. [run]

## Clients

- A client needs a login session first. Our test program created one with `SLSessionOwnerCreateNewSessionWithAuditSessionID` and switched to it, using a faked entitlement. [run]
- Another process could then connect with `SLSMainConnectionID`, create and order a window, and see it in `CGWindowListCopyWindowInfo`. [run]
- Creating a second display with `CGVirtualDisplay` from the client failed in its `spawnProxy` RPC. [run]

## Compositing

- A window's backing is an `IOSurface`; the server composites into a BGRA surface the size of the display. [run]
- A window shadow appears as a separate 8-bit (`L008`) surface larger than the window (366×246 for 320×200). [run] [inferred]
- **The client's drawing never arrived.** It filled four colored quadrants and the server composited plain white. [run]
- The likely reason is that pixels cross processes through `IOSurface` Mach ports, and our stand-in for the driver was only in the server, while the client's `IOSurfaceCreate` failed. [inferred]
- Capture from the client (`CGWindowListCreateImage`, `CGDisplayCreateImage`) returned blank or no images. [run]

## Render server in QuartzCore

- The CoreAnimation render server that WindowServer registers as `com.apple.CARenderServer` is QuartzCore code. Big Sur `20G1443` QuartzCore has its message handlers as local symbols (`_XRegisterClient`, `_XRenderDisplayLayerShmem`, `_XRenderDisplayContextListShmem`, `_XCreateImageSlot` and others). [binary]
- Entry points to host and drive it: `CARenderServerStart`, `CARenderServerShutdown` and `CARenderServerRenderLayer` are in QuartzCore's export trie; `CARenderServerRegister`, `CARenderServerIsRunning` and `CARenderServerGetServerPort` are external symbols in its symbol table. [binary]
- It starts without a Metal device, a display or WindowServer. On Darling an ordinary program hosted it and drew the layers of another process on the CPU. [run] Our server doesn't use it yet: that is [goal 28](https://github.com/SugarplumProject/sugarplum/issues/102).
