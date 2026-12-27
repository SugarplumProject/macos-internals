# How to use this part

The guide and the reference are mostly about the messages between apps and WindowServer. This part is about everything around them. It says how an app starts, who decides that it is in front, how a menu stays open, and which other services Finder and the Dock depend on.

It is for looking things up, so you can start on any page. A fact about one message is in the [reference](../reference/overview.md), and the pages here link to it.

Everything is about Big Sur 11.7.11 (`20G1443`, Intel) unless a page says otherwise. The marks say how we know a fact, as [everywhere](../reference/reading.md#marks) in the book. One that ends a line or a list covers everything since the mark before it. A name such as `_MBarHit` with an address such as `0x7fff288eb987` is a function in Apple's shared cache.

Many facts were first seen when something broke on [Darling](https://www.darlinghq.org/). What only Darling lacks is in [an appendix](../appendix/darling.md).

## Starting apps

- [Starting an app](starting-an-app.md)
- [Preferences and the sandbox](preferences.md)
- [The shared cache](shared-cache.md)
- [LaunchServices](launchservices.md)
- [RunningBoard](runningboard.md)

## Windows

- [SkyLight's API](skylight-api.md)
- [Windows](windows.md)
- [Order and levels](ordering.md)
- [Layers and drawing](layers.md)
- [Displays](displays.md)
- [Spaces](spaces.md)

## Input and activation

- [Events in the app](events.md)
- [Background events](background-events.md)
- [Activation](activation.md)
- [Key focus](key-focus.md)

## Menus

- [The menu bar](menu-bar.md)
- [Menu tracking](menu-tracking.md)
- [Status items](status-items.md)

## Finder, Dock and panels

- [Finder](finder.md)
- [The Dock](dock.md)
- [Save and open panels](save-and-open-panels.md)
- [Icons](icons.md)

## Below the frameworks

- [Apple's WindowServer](apples-windowserver.md)
- [IOSurface and IOKit](iosurface.md)
- [Mach messages](mach-messages.md)
