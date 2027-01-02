# Layers and drawing

CoreAnimation gives a window its contents as a tree of layers. On a Mac a render server draws the tree, and [ours](../reference/windows/surfaces.md#setwindowlayercontext) does so in every session. Without one the app has to draw it itself. The two sections on drawing in software say what that takes, for anyone who builds a server without a render server. They are from the time when Sugarplum worked that way.

## Layer contexts and surfaces

- QuartzCore creates a `CAContext` by calling `SLSCreateLayerContext`, and drops the context on any non-zero result. [binary]
- It also probes that function with cid `0x21cef90` and NULL pointers. Real SkyLight answers with the cid, which selects the remote render server. Returning an error keeps rendering in the app. [binary] [run]
- A surface is added to a window, given window-relative top-left bounds (a `CGRect` passed on the stack), bound to a context ID (kind 4; kind 1 names a window) and ordered. [binary]
- `SLSOrderSurface` place: 1 above, -1 below, 0 out. [binary]
- **Our render server** draws a surface's layers with their origin at the window's and cuts them off at the surface's bounds. This has only been seen with surfaces that cover the whole window, as all of Dock's do [run], where it makes no difference whose origin it is. What Big Sur does with a smaller surface is not known.
- `SLSAddSurface` writes 0 to its out-pointer and returns nonzero on failure. `SLSSetSurfaceBounds` sends `CGRectIntegral` of the bounds. `SLSBindSurface(cid, wid, sid, int kind, int flags, uint32_t id)` returns 1000 for a window the client does not know. [binary]
- `SLSGetWindowResolution` asks WindowServer the first time and then answers from the client's record of the window. [binary]

## Which windows AppKit flushes

- AppKit calls `SLSFlushWindowContentRegion` and `SLSFlushWindow` for the menu bar window, but not for the browser windows of Finder, which host layers: the trace shows no flush call for those after a view change. [run]

## The cost of drawing layers in software

Drawing with `-[CALayer renderInContext:]` under Darling. The times are from our test VM at 2560×1600 pixels.

- A layer with a shadow or filter is drawn inside a CoreGraphics transparency layer. The shadow is a Gaussian blur that runs on the CPU in vImage convolution, spread over dispatch worker threads. [run]
- The transparency layer is as large as the context's clip, not the layer. Dock's tree covers about 280x150 points, but its window is the whole screen, so one `shadowRadius` of 20 blurred the full window: 264 ms per frame, 58% of all samples in convolution. Clipping the context to the union of the visible layers' frames, grown by about three shadow radii, cut a frame to 33 ms with the same pixels. [run]
- The blur costs about kernel width times area and does not change between frames while the shadow's layer does not. Dock's floor layer is its only shadowed layer. Leaving shadows out of frames drawn while the window is changing, then drawing one full frame once it settles, brought a frame to 11 ms. [run]
- Layer shadow opacity can be set to zero and restored around a render inside a `CATransaction` with actions disabled. The render has to run on the thread that owns the layers. [inferred]
- Comparing a frame without shadows with the last one shown never settles if that one has shadows: the two take turns. It has to be compared with the last frame without shadows instead. [inferred]
- Dock does not flush its windows after a CoreAnimation commit, so a run-loop observer repaints surface windows. A 100 ms minimum interval between passes capped Dock at 10 frames a second before render time counted. [run]

## Menus drawn in software

What `renderInContext:` does to a light Big Sur menu, and how to repair it.

- With no render server, the menu's material is an ordinary opaque layer the size of the window, 0.9176 grey. Its root layer clips to a corner radius of 6 points. [run]
- The enabled items' labels are in one layer over it whose `compositingFilter` is the string `plusD` (plus darker). Disabled items and key equivalents are in a second layer without a filter. [run] [mac]
- Drawing the whole tree with `renderInContext:` replaces the panel under the enabled labels with nearly transparent pixels (alpha 1 of 255). An `NSMenu` drawn the same way on a real Big Sur `20G1443` has them too, so this is Apple's code and not Darling: 9,323 of 43,472 pixels for three items. [mac]
- Measured there and no help: filling the bitmap before drawing, `multiplyBlendMode` or `darkenBlendMode` instead of `plusD`. Without a filter the whole panel is lost. The label layer alone, over a filled bitmap, draws correctly, and so does a small tree made by hand. Which step of QuartzCore's drawing goes wrong is not known. [mac]
- Filling the panel's color in behind the finished drawing closes the holes. The labels are then blended normally, a little lighter than plus darker makes them. [run]

The render server does not have this problem. Drawn by Apple's own one on the CPU, Calculator's View menu has no holes, and its labels are as dark as they should be. [run]

## Accent-colored controls

- CoreUI colors the active form of a control, such as the blue default button, with CoreImage filters. When CoreImage has no device to render on, the fill is missing and only the button's white text is left. [run]
- Without a GPU, CoreImage renders on OpenCL's CPU engine. Its kernels are compiled at run time with Apple's own copy of LLVM 3.2 (`libLLVMContainer.dylib`). [binary] [run]
- The daemon `CVMServer` has them compiled. It asks `CVMCompiler`, which launchd runs as the user, and hands the result to the app. It keeps what was compiled, so a second app gets the same kernel in 5 to 7 ms instead of about 20. [run]
- The compiled kernel is a Mach-O library that the compiler signs ad hoc. `CVMServer` writes it to `/private/var/db/CVMS`, has `AppleMobileFileIntegrity` in the kernel trust its hash, and the app loads it from there. If that fails, the app gets `CVMS_ERROR_CODESIGN_ERROR`. [binary] [run]
- In the macOS installer, where the daemon does not run, the client library loads `libCoreVMClient.mono.dylib` and compiles in the process. It chooses by the environment variables `__OSINSTALL_ENVIRONMENT` and `__FORCE_BASESYSTEM_MONO`. About 50 other frameworks contain the name of the first one, so it should not be set for the whole process. [binary] [run]
- Every process that finds the OpenCL device tries to use it. `iconservicesagent` then needs the compiler too, or its document icons are blank. [run]
