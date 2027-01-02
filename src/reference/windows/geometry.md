# Geometry and regions

## ShapeWindow

{{routine ShapeWindow}}

> **Our server:** answered. The size becomes the region's bounds. A size that does not fit the desktop's coordinates gets -304.

## MoveWindowOnMatchingDisplayChangedSeed

{{routine MoveWindowOnMatchingDisplayChangedSeed}}

> **Our server:** answered. Moves the window only if the seed is current.

## SetWindowOriginRelativeToWindow

{{routine SetWindowOriginRelativeToWindow}}

> **Our server:** answered. The place is rounded to whole points, and one that is not on the desktop's scale, such as a NaN, is refused. `attach` works as in [AddWindowToWindowMovementGroup](ordering.md#addwindowtowindowmovementgroup), so only if the sender may change both windows, and it never detaches one.

## GetWindowShapeBounds

{{routine GetWindowShapeBounds}}

> **Our server:** answered.

## GetWindowTransform

{{routine GetWindowTransform}}

> **Our server:** answered, from the window's origin and its stored transforms, for any window and with the identity for the menu bar, window 3.

## SetWindowTransform

{{routine SetWindowTransform}}

> **Apps:** AppKit animates TextEdit's window with it when the window opens. [mac]

> **Our server:** answered. The window is drawn at the scale and place that its transforms give together. It is at least one pixel. If they turn, shear or mirror it, it is drawn as if it had none. Events, [FindWindow](../events/hit-testing.md#findwindow), moves and the window lists go by the frame [inferred]. The options are kept and not used, and a window keeps at most 16 transforms, a limit we chose.

## GetScreenRectForWindow

{{routine GetScreenRectForWindow}}

> **Our server:** answered. A window that is turned or sheared gives its frame, where our server draws it.

## SetWindowWarp

{{routine SetWindowWarp}}

> **Our server:** provisional. The window is drawn as it is ([#290](https://github.com/SugarplumProject/sugarplum/issues/290)). The grid is checked as on Big Sur, and a missing or another app's window gets status 0 too.

## GetWindowSnappingRects2

{{routine GetWindowSnappingRects2}}

> **Apps:** AppKit asks when a live resize starts. [mac]

> **Our server:** answered. It sends the whole frame, with all its edges, of a window that is partly covered, and leaves one out only if a single window in front covers it. It ignores movement groups and that property.

## SetWindowOpaqueShape

{{routine SetWindowOpaqueShape}}

> **Our server:** stored. Drawing does not use it.

## SetWindowEventShape

{{routine SetWindowEventShape}}

> **Our server:** stored. Event routing does not use it.

## SetWindowRegionInline

{{routine SetWindowRegionInline}}

> **Our server:** stored. At most 64 per window. Event routing does not use it.

## DeleteWindowRegion

{{routine DeleteWindowRegion}}

> **Our server:** stored. Removes the stored region.
