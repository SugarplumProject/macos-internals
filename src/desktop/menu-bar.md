# The menu bar

The bar on the screen is one window of WindowServer's own, number 3. Each app draws its titles into windows that are never shown, and the server copies them. The guide tells how that was found: [The bar that wasn't there](../guide/the-bar-that-wasnt-there.md).

## The app's side

- Each app draws its own menu bar in windows titled `Menubar`. [run] On real macOS that window stays off screen and WindowServer shows its contents in a menu bar window of its own: see [Menu bar tracking on real macOS](menu-tracking.md#on-a-mac-step-by-step). [mac]
- `SLSSetMenuBars(cid, bars, attributes)` returns 0, or `0x3e9` for a NULL `bars`, and `SLSCopyActiveMenuBarDisplayIdentifier(cid)` a +1 CFString: the main display's UUID that the Spaces calls report. The dictionaries of `bars` have `menuBarImageWindow`, `menuBarInactiveImageWindow`, `menuBarStatusBarAvailableSpace`, `menuBarFlags`, `kSLMenuBarIsRevealedKey` and `menuBarMenuTitlesArray` (rectangles), and `attributes` the tint color (`menuBarTitleMaterialTintColor`), `kSLSMenuBarReduceTransparency`, `kSLSMenuBarIncreasedContrast` and `menuBarRTL`. [binary]

- **Our server** keeps the bar as a window of its own, number 3, as Big Sur does. [mac] A press on it goes to the front app as an event for window 3, with the window location equal to the screen point, and activates nobody. Drags and the release stay with the app that got the press. It draws the pill behind a highlighted title in the grey that Big Sur has without a GPU [mac], and does not use the tint yet. [run]

- On Big Sur `20G1443`, HIToolbox's `WindowData::ResetCGContext` resets the transform on the context from `SLWindowContextCreate`, then translates and flips it in points. This discards scaling applied with `CGContextScaleCTM`. [binary]
- Setting `kCGContextDeviceScale` on the [bitmap delegate](https://github.com/SugarplumProject/rust/blob/main/crates/sys/src/coregraphics.rs) keeps the device scale through that reset. At 2×, Calculator's menu labels and Apple logo then occupy rows 6–37 of the 48-pixel bar. With only the drawing transform scaled, they occupied rows 27–43. [run]
- HIToolbox `_GetMenuTitleBounds` gives each title's rectangle in top-left global coordinates. `NSMenu` itself wants bottom-left screen points. [binary] [run]
- Big Sur backs `NSMenu` with `NSCarbonMenuImpl`, reached through `_menuImpl` and `_principalMenuRef`. [binary]

## Whose bar is shown

From traces on a Mac with one display and no GPU, December 20, 2026.

- WindowServer draws the bar of the front connection of the current space. `rebuild_one_menu_bar` takes the space's front connection, then that connection's stored bar record. [binary]
- `SLSSetMenuBars` only stores the caller's record (in its connection property `menuBarAppBarInfos`) and rebuilds the spaces the caller already owns. A background app's call changed nothing on screen; the stored record was drawn as soon as that app came to the front. [binary] [mac]
- The owner changes when the front process changes to a regular app: `_XSetFrontProcess` or a desktop click → `CPXSetFrontProcess` → `SetFrontProcessRec` → `pkgForegroundSwitchNotifyProc` → `PKGAcquireMenuBarsAfterAppActivation` → `PKGManagedSpaceSetFrontConnection`, then a rebuild with the new owner's stored record. The app's own `SLSSetMenuBars` follows 4–20 ms later, or comes just before when its activation starts in the app (desktop click). Hiding the front app or killing it moves the owner to the next regular app the same way. [mac]
- UI-element and background processes (SystemUIServer, ControlCenter, Spotlight, TextInputMenuAgent) never call `SLSSetMenuBars` and have no menu bar window. Making one of them the front process skipped the acquire step, and the bar kept the last regular app's titles. [mac] A flag bit (`0x40`) in `pkgForegroundSwitchNotifyProc` gates the acquire, and `SetFrontProcessInternal` sets it for a regular app only. [binary] In a trace it was set at every switch to a regular app and never at one to a UI element (December 31, 2026). [mac] Where the server gets an app's type is in [Activation](activation.md#regular-apps-ui-elements-and-background-only-apps).
- When a launching app becomes the owner before its first `SLSSetMenuBars` (100–140 ms later), the server has no record for it and the previous owner's bar stays on screen until the first record arrives. The bar is never blank. [mac]
- `menuBarStatusBarAvailableSpace` is the bar width minus the app's titles, as an `int32` (HIToolbox `HIMenuBarView::GetAvailableSpace`); it came out as the right edge of the last title plus 10 points. [binary] [mac] The server gives status items the rightmost `min(available, bar width)` points, places them from the right, and orders out every item from the first one that does not fit, notifying its owner. Visible items do not move. It recomputes on every owner change, `SLSSetMenuBars` from the owner, and status window registration or removal. [binary] [mac] With five items of 300 points, 340 available showed all, 244 hid the input and Wi-Fi items, and 150 hid all. [mac]
- The app handles its own overflow: HIToolbox condenses its title spacing, then truncates the widest title in a loop, measured against the whole bar width and never against status items. [binary] [mac]
- `SLSCopySystemStatusBarMetrics` returns display identifiers and appearances but no widths; AppKit calls it, HIToolbox does not. [binary] [mac]
