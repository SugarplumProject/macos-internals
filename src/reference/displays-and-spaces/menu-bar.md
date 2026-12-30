# Menu bar

## SetMenuBars

{{routine SetMenuBars}}

> **Our server:** answered. Reads the first bar only, as there is one display. Not used: the light and dark windows, the full-screen windows, the materials, the filter, the space, the display id and the second title ([#69](https://github.com/SugarplumProject/sugarplum/issues/69)).

## GetRevealedMenuBarBounds

{{routine GetRevealedMenuBarBounds}}

> **Our server:** answered.

## InterruptMenuBarReveal

{{routine InterruptMenuBarReveal}}

> **Our server:** provisional. Does nothing: the menu bar is never hidden.

## SetActiveMenuBarDisplayIdentifier

{{routine SetActiveMenuBarDisplayIdentifier}}

> **Apps:** Calculator sends it when it opens a menu. [mac]

> **Our server:** provisional. Not acted on: there is one display.

## GetMenuBarAutohideEnabled

{{routine GetMenuBarAutohideEnabled}}

> **Our server:** answered. The menu bar never hides.

## CopyActiveMenuBarDisplayIdentifier

{{routine CopyActiveMenuBarDisplayIdentifier}}

> **Our server:** answered. There is one display, and it is the main one.

## MenuBarExists

{{routine MenuBarExists}}

> **Apps:** SystemUIServer waits for a menu bar before it loads its [menu extras](../../desktop/status-items.md). [mac]

> **Our server:** provisional. Always 1, because it draws a bar from the start. It has no session state like Big Sur's.

## GetMenuBarUsesRTLLayoutOnDisplayLegacy

{{routine GetMenuBarUsesRTLLayoutOnDisplayLegacy}}

> **Our server:** answered. It is `menuBarRTL` in the record of the [bar](#setmenubars) on screen.

## CopySystemStatusBarMetrics

{{routine CopySystemStatusBarMetrics}}

> **Our server:** provisional. Its one display with appearances [0] and current appearance 0, as in the samples.

## SystemStatusBarGetWindowPreferredPosition

{{routine SystemStatusBarGetWindowPreferredPosition}}

> **Apps:** AppKit asks each time the item moved. [mac]

> **Our server:** answered. Any client may ask; Big Sur's also checks a right to the window. [binary]
