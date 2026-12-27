# SkyLight's API

The functions that SkyLight gives to the frameworks and apps in the same process. Most of them send one of the messages in the [reference](../reference/overview.md). Signatures and addresses of many are next to each function in [our former replacement for SkyLight](https://github.com/SugarplumProject/sugarplum/blob/1dfc727/crates/skylight-ffi/src/lib.rs).

## Loading

- Apple's SkyLight links CoreGraphics and QuartzCore. CoreGraphics links back to SkyLight with `LC_LOAD_UPWARD_DYLIB`. [binary]

## Shape of the API

- CoreGraphics' `CGS*` names re-export `SLS*` functions in SkyLight. [binary]
- Many `SLS*` setters only send a request and return nothing. Callers that expect a status ignore it. [binary]
- Return and out-parameter widths matter: some booleans are one byte, errors are 32-bit (0, 1000 failure, 1001 illegal argument). [binary]
- `SLSTransactionCreate` returns an owned CF object that AppKit releases after commit. Returning NULL crashes in `CFRelease`. [run]

## What apps call at launch

Seen on a Mac without a GPU, with our [SkyLight tracer](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/README.md) on December 20, 2026.

- SkyLight exports 1502 functions; no two share an address, so interposing one name never catches another [binary]. The `CGS*` names apps such as Dock import are not SkyLight's: CoreGraphics exports them and calls the `SLS*` function [binary].
- `DYLD_INSERT_LIBRARIES` interposing reaches calls made from AppKit, HIToolbox and CoreGraphics inside the shared cache, and from launchd agents when the variable is set with `launchctl setenv` in the GUI domain before the job restarts [mac].
- A launch plus a few idle seconds of Calculator, TextEdit, Finder and Dock calls 236 distinct SkyLight functions (Calculator 177, TextEdit 136, Finder 185, Dock 79, tracer records included) [mac].
- The most frequent of the 127 that our former replacement for SkyLight did not have: `SLPixelAccessRelease` (all four apps), the `SLSDevice*` family (`GetResolution`, `GetGeometry`, `GetProfile`, `Lock`, `Unlock`; Calculator and Finder), tracking and structural regions (`SLSAddTrackingRegion`, `SLSStructuralRegionSetEventMask`, `SLSTrackingRegionSetIsEnabled`, `SLSRemoveStructuralRegion`), `SLSRegisterConnectionNotifyProc` (all four) and the gesture submask pair [mac].
- `SLSAddTrackingRegion` returns a new region ID in `rax` (TextEdit: `0x139e`, `0x139f`, …), after which AppKit enables each region (`SLSTrackingRegionSetIsEnabled`) and sets structural regions and their event masks (`SLSStructuralRegionSetEventMask`, `…SetShape`, `…SetClippedByWindow`, `SLSRemoveStructuralRegion`). [mac] If the function returns 0, as Darling's own SkyLight does, TextEdit makes none of the calls that follow, and tracking areas and cursor rectangles never reach WindowServer. [run]
- Window properties set during these launches (`SLSSetWindowProperty`): `SpacesUnmovable` (true on Finder's desktop window, false elsewhere), `SetsCursorInBackground` false on the menu bar image window, `kCGSWindowTitle` on each Dock window (`Desktop Picture - DefaultDesktop.heic`, `LPSpringboard`, `Dock`) and `CaptureOnlyEventRegion` true on Dock's two windows. No fade key. [mac]
- TextEdit fades its first document window in: seven steps over about 190 ms, each a `SLSSetWindowTransformAtPlacement` plus `SLSSetWindowAlpha` (0.05 up to 1) between `SLSDisableUpdateToken` and `SLSReenableUpdateToken`. [mac]
- `SLSDisableUpdateToken` returns a 64-bit token; `SLSReenableUpdateTokenWithSeed` gets its low 32 bits and a NULL third argument, and returns nothing useful. AppKit pairs them around shadow, alpha and transform changes. [mac]
- `SLSCreateLayerContext` is called once per app at launch, as QuartzCore's capability probe (cid `0x21cef90`, NULL pointers), and real SkyLight returns the cid. AppKit windows then get `SLSSetWindowLayerContext`. [mac]
- Dock builds its three windows without AppKit: each gets one full-screen surface (`SLSAddSurface`, `SLSSetSurfaceBounds` 1280×800, `SLSSetSurfaceOpacity` 0, `SLSBindSurface` kind 4 to a context ID, `SLSOrderSurface` place 1). Dock made no flush and no update-token call in the trace, so WindowServer draws those contexts itself. [mac] [inferred]
- Every AppKit app registers the same connection notifications at launch (`SLSRegisterConnectionNotifyProc(cid, proc, type, refcon)`, by argument registers): types 904–907 together with `SLSPackagesEnableConnectionWindowModificationNotifications` and `…OcclusionNotifications`, then 102, 103, 1200, 1201, 101, 119, 121, 125, 912, 913, 1504, 1205 (four-character refcon `dck5`) and 760 (`shch`). Activation adds 115 (`dcf2`), 119 (`dcpc`), 118 (`dcfg`), 121 (`dasc`), 761 (`shds`), 762 (`shen`), 1308 and 1401 (Finder registers 1401 at launch). `SLSRegisterNotifyProc(proc, type, refcon)` gets 1511 at launch and 203 and 206 at activation. Dock adds 1500–1503, 750, 751, 106, 107, 1411–1414 and 1418–1422, and posts 1200 and 1201 with `SLSPostBroadcastNotification`. [mac]
- Apple's apps leave through sudden termination, so an `atexit` handler in an inserted library does not run when they quit [mac].
- Darling's dyld, like Big Sur's, ignores an interpose entry whose target is a weak symbol that is missing, so one tracer build loads on both [binary] for Darling's source, [run] for Calculator.
