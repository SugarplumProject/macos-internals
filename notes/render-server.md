# The CoreAnimation render server

## The render server needs no display, GPU or WindowServer

2026-12-29 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#252

An ordinary program can host the render server: `CARenderServerRegister(NULL)`, which checks in `com.apple.CARenderServer`, then `CARenderServerStart()`, which starts a thread that waits on a set of Mach ports. SkyLight calls them in the same order [binary]. Both return a boolean. Neither looks for a display, IOKit or Metal [binary], and on Darling both succeeded with no WindowServer running [run].

Another process connects with `+[CAContext remoteContextWithOptions:]`. That never asks `CGSCreateLayerContext`; only `-initWithCGSConnection:options:`, which AppKit uses for its windows, does [binary]. The option `port_name` chooses another service name [binary]. When the client exits, its context is gone from the server within about 10 ms [run].

The host finds a context with `CARenderContextById`, which returns a reference to release with `CARenderRelease` [binary]. Each commit raises `CARenderContextGetCommitSeed` by one and posts notification 5, which `CARenderNotificationAddObserver(5, context, callback, argument)` delivers [run], on the server's own thread [binary].

## Drawing a context on the CPU into any memory

2026-12-29 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#252

QuartzCore has a CPU renderer beside those for Metal and OpenGL, and SkyLight uses it without a GPU [binary]. The steps: `CARenderOGLNew` with the value of `kCARenderSoftwareCallbacksRef`; `CARenderUpdateBegin`, `CARenderUpdateAddContext` and `CARenderUpdateAddRect`; `CARenderSoftwareSetDestination(renderer, data, rowbytes, 32, NULL, 0, x, y, width, height)`; `CARenderOGLRender`; `CARenderUpdateFinish`. The 32 is bits per pixel, and the result is BGRA with premultiplied alpha. It draws into memory of the caller, also a `memfd` that a Linux process made and sealed [run].

y = 0 goes to the last row of the memory, or to the first if bit 0 of `CARenderOGLSetFeatureFlags` is set [run].

It drew colors, bitmaps, text, a blurred shadow and a layer with the filter `plusD` over a grey panel. The panel stays opaque under that layer, so the holes that `renderInContext:` leaves in menus are not there [run]. A full redraw of 2560×1600 pixels took 2.5 to 4.1 ms (medians of three runs) in our VM, for a tree with one large layer, seven small ones and one small shadow [run]. A large shadow was not measured.

The calls `CARenderServerRenderLayer` and `CARenderServerRenderDisplay` are another way: they send the server a message that names a display, and it checks the sender's entitlements [binary].

## How a layer's contents reach the server

2026-12-29 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#252

What a layer draws is in a `CABackingStore`. On Darling none of the four in our test was in an `IOSurface`, a 13 MB one included [run], so they were in the other kind of memory QuartzCore has for them, a Mach memory entry [inferred]. It allocates that as purgeable memory and shares it with `mach_make_memory_entry_64` and the flags `0x500003`: `MAP_MEM_VM_SHARE`, `MAP_MEM_USE_DATA_ADDR`, read and write. Memory that is only read gets `0x500001`. The server maps it with `VM_FLAGS_RETURN_DATA_ADDR` [binary]. Darling supports both [run]. Ordinary memory of the app, such as that of a small `CGImage`, is copied into the message instead [binary].

For debugging: `CARenderUpdatePrintTrees` prints the whole tree the server has. With `QUARTZCORE_LOG_FILE=stderr` in the environment, it and QuartzCore's own messages go to stderr instead of `os_log` [run]. It prints `(surface …)` for an `IOSurface` and `(image …)` for other memory [binary].

## An AppKit window drawn by a render server beside WindowServer

2026-12-29 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#253

Calculator, on Darling with Apple's SkyLight and a small program that hosts the render server, connected to it by itself: nothing had to be changed in the app. It then sent WindowServer `SetWindowLayerContext` and never `CreateLayerContext`. The host drew the context on the CPU and got the whole window, with its rounded corners, title bar buttons and digits [run]. So the app needs the service only under its name; that WindowServer hosts it on a Mac is not visible to the app [inferred].

The window's root layer is named `NSCGSWindow`, starts at 0,0 and is as large as the window in points. Its layers have y going up, so with bit 0 of the feature flags set the picture is upside down. None of Calculator's contents was in an `IOSurface` [run].

SkyLight's own CPU drawing leaves that bit to the caller and always sets 0x80. For a display with 2 pixels per point it calls `CARenderOGLSetScale(renderer, 2.0)`; the update rectangle and the destination are then in pixels [binary].

## Who hears of a commit, and when an animation needs a frame

2026-12-29 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#253

`CARenderNotificationAddObserver` with NULL as the object hears of the commits of every context. SkyLight registers its observers like that at startup [binary]. `CARenderUpdateGetNextTime` says when an update has to be drawn again because of an animation, and gives infinity if nothing moves [run].

Behind the window's contents AppKit puts a layer named `NSCGSWindow capture backdrop`, of the kind that blurs what is behind the window. It captures only (`captureOnly`) and is marked `windowServerAware` [run].

## Drawing outside the app makes Calculator answer keys faster

2026-12-29 · 20G1443 · [run] · SugarplumProject/sugarplum#253

With the layers drawn by Apple's render server in a process of its own, Calculator showed a key 27 and 24 ms after it was pressed (medians of two runs with 13 answered presses each, at 2 pixels per point). With our library drawing them inside the app with `renderInContext:` it was 168 and 197 ms in two runs of the same day. In all four runs one of the 14 presses got no frame.

A window gets its context before it has a size: Calculator's was 0x0, then 326x261, 326x215 and 232x321 points while the app set itself up. The menu's was 2x2 points at some time too.

## An app does not come back when the render server goes

2026-12-29 · 20G1443 · [run] · SugarplumProject/sugarplum#254

The program that hosts the render server was killed while Calculator was open. Calculator kept running and its menu still opened in WindowServer's window list, but no window got another picture. A new render server that registered the same name 9 seconds later changed nothing for it in the 8 seconds after that. So QuartzCore in the app does not make its contexts again when the server is gone [inferred]. A Calculator that was started after the new server was up was drawn by it [run].

On a Mac this hardly matters, because WindowServer hosts the render server and its end takes the session with it. It matters for anyone who runs the two apart.

## Where the render server's picture differs from `renderInContext:`

2026-12-29 · 20G1443 · [run] · SugarplumProject/sugarplum#253

Calculator at 2 pixels per point, drawn in the app with `renderInContext:` and by the render server on the CPU, on Darling. In the window 27 pixels differ by more than 32 of 255, all others by less; the orange keys have a slightly different shade. In the View menu the upper items' text is a fraction of a pixel lower, and two of the three separators are fainter, as if spread over two rows. Not compared with a Mac.

## Finder, TextEdit and Dock drawn by a render server beside WindowServer

2026-12-30 · 20G1443 · [run] · SugarplumProject/sugarplum#255

With nothing changed in the apps, Finder, TextEdit, Calculator and Dock connected to the program that hosts Apple's render server, and it drew all their windows. AppKit's windows have a context of their own. Each of Dock's three windows has none, but one surface that is bound to a context and covers the whole window.

Drawn that way Dock's floor has its shadow. Finder's desktop window is see-through where it has no icons. `renderInContext:` filled it with opaque grey, (128, 128, 128), which hid the desktop picture that Dock draws in a window below.

Finder, TextEdit and Calculator were also started without `-NSWindowHostsLayersInWindowServer NO`, and looked right.

## Windows drawn by the render server are matched to the display's color profile

2026-12-30 · 20G1443 · [run] · SugarplumProject/sugarplum#255, SugarplumProject/sugarplum#112

An sRGB color comes out converted to the color profile that WindowServer names for the display. The selection in Finder went from (0, 99, 225) to (6, 91, 225), and Calculator's orange from (255, 159, 10) to (253, 159, 16), compared with `renderInContext:` into an sRGB bitmap. Converting the two sRGB colors with the ICC profile in our server's `CopyColorSpace` reply, using Little CMS, gives exactly these values. This is the different shade of the orange keys in the entry about `renderInContext:` above.

Whether QuartzCore converts in the app or in the render server was not checked. A server that names the wrong profile gets slightly wrong colors everywhere, without an error.
