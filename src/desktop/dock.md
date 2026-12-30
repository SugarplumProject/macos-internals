# The Dock

The Dock does not use AppKit for its windows, and it does more than show icons: it manages Spaces, the desktop picture and the app switcher. Its program file is [protected](shared-cache.md#binary-formats). The guide tells its start as a story: [The Dock gives up](../guide/the-dock-gives-up.md).

- Dock aborts from its own code if `CGSCopyManagedDisplaySpaces` returns NULL. It needs a managed display with at least one user Space. See [Spaces](spaces.md). [run] [binary]
- It draws through [surfaces](layers.md#layer-contexts-and-surfaces) bound to `CAContext`s. [binary] It commits its layers to the render server and flushes no window afterwards, so a server has to draw when a context is committed. [run]
- It commits Core Animation transactions without flushing its windows, so a program that draws its layers has to watch the run loop. CoreAnimation's commit observer runs at order 2,000,000. [run] [binary]
- Something in Dock keeps waking its run loop after each pass, so compare each picture with the last one. [run]
- On Big Sur, Dock counts displays with `SLSGetPotentiallyActiveDisplayList` (count, then count + 5), asks `SLDisplayIsOnline`, vendor and model, opens a second connection (`SLSNewConnection`) and creates the desktop picture window there at `INT32_MIN + 24`, ordered in, before `LPSpringboard` and `Dock` (level 20) on its main connection. [mac]
- If `SLSGetPotentiallyActiveDisplayList` reports no display, Dock skips all of that and makes two windows. [run] Under Darling its desktop picture window shows a plain blue, RGB (81, 126, 185). The window is titled `Desktop Picture - DefaultDesktop.heic`, but that file is not on our test system, so the blue is probably what Dock falls back to ([SugarplumProject/sugarplum#149](https://github.com/SugarplumProject/sugarplum/issues/149)). [run] [inferred]
- Big Sur's `SLSCopyManagedDisplaySpaces` names the display `FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF`, the same value as `SLSCopyActiveMenuBarDisplayIdentifier`. [mac] Our server returns the display's UUID.
- Dock uses three connections on Big Sur: the main one with the windows `LPSpringboard` and `Dock`, a second one for the desktop pictures, and a third for the app switcher, which it opens at Command-Tab. It ties the others to its application with one request each ([SetAuxConn](https://github.com/SugarplumProject/skylight-protocol/blob/main/definitions/routines/connections/SetAuxConn.sky)). [mac]
- The main connection orders the app switcher's window in and gives it system level 498, although the third one owns it. It can because it is the session's [universal owner](https://github.com/SugarplumProject/skylight-protocol/blob/main/definitions/routines/connections/SetUniversalOwner.sky). A server that lets only the owner change a window never shows the switcher. [mac] [binary]
- Dock tells other apps where it is twice: it [broadcasts](https://github.com/SugarplumProject/skylight-protocol/blob/main/definitions/routines/events/PostBroadcastNotification.sky) its rectangle, and 1 or 2 ms later sets it in the server. [mac]
- The `SLSWindowQueryKey*` constants are CFStrings equal to their own names. [binary]
- It imports about 108 SkyLight functions directly and 184 `CGS*` functions through CoreGraphics, 59 of them for Spaces. [binary]
- Clicking a persistent tile launches the app through [RunningBoard](runningboard.md). [run]
