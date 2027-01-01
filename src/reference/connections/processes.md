# Processes

A process serial number (psn) is two words, high then low. The high word was 0 in every sample.

## CreateApplication

{{routine CreateApplication}}

> **Our server:** stored. Keeps the psn and the name. A psn that is registered already gets -50, and 0:0 gets -108. It does not read the words before the pid and after the name: it registers the sender itself, whose notification bits start at 0x10. A pid that is not the sender's or another reserved psn gets -304. It does not see what LaunchServices reserved, so the first to ask gets any other psn.

## SetProcessNotifyInterests

{{routine SetProcessNotifyInterests}}

> **Our server:** stored, for every connection of the process. They count as those of [SetConnectionNotifyInterests](state.md#setconnectionnotifyinterests) do. A list that a connection does not take by its operation gets 1010, as on Big Sur.

## SetNotifications

{{routine SetNotifications}}

> **Our server:** stored. The same formula. The bits of the key focus events decide who is sent them; the others are not used. An unknown psn gets -50, and so does one of another connection.

## SetFrontProcess

{{routine SetFrontProcess}}

> **Our server:** answered. Activates the app, brings all its windows forward if `options` has 0x100 (on a Mac the app is told to), and queues its [activation events](../formats/events.md#event-stream), which wait until LaunchServices [has been told](../../desktop/activation.md#what-launchservices-has-to-know). Only a regular app gets the menu bar too. A background-only app gets -606 if another app is visible, unless LaunchServices keeps the type that it had before: the [Mach relay](https://github.com/SugarplumProject/rust/blob/main/crates/mach-relay/src/relay/front_app.rs) then gives it that back. An unknown psn gets -600.

## SetLastDeactivated

{{routine SetLastDeactivated}}

> **Our server:** answered. Only logs it: nothing was found in SkyLight that reads the number. The app stays in front until another one comes there.

## GetNextToFrontProcess

{{routine GetNextToFrontProcess}}

> **Apps:** Dock, Finder, TextEdit and Calculator ask for it, mostly as an app quits. [run]

> **Our server:** answered. The regular app that was in front last, of those still connected, or the owner of the menu bar if a UI element is in front. It leaves out hidden apps, and one that was never in front.

## GetKeyFocusProcess

{{routine GetKeyFocusProcess}}

> **Our server:** answered. Zeros when there is neither.

## StealKeyFocusReturningID

{{routine StealKeyFocusReturningID}}

> **Apps:** SystemUIServer and ControlCenter do it while a menu of theirs is open. [mac] The options were 0xc80 from SystemUIServer and 0x80 from ControlCenter, and 0x880 in four recordings. [mac]

> **Our server:** answered. The same rules, with at most 64 ids for a connection; more get 1000. The process is not asked whether it may be frontmost, which Big Sur does.

## ReleaseKeyFocusWithID

{{routine ReleaseKeyFocusWithID}}

> **Our server:** answered. The id of another connection gets 1010 like an unknown one, so that no client can take the keys away from another.

## EventAppUnresponsiveStatus

{{routine EventAppUnresponsiveStatus}}

> **Apps:** loginwindow asks just before a process sends its [CreateApplication](#createapplication), and gets 1001. [mac] Dock asks about two other apps as it starts, and gets status 0. [mac]

> **Our server:** answered. Every application is responsive.

## AppShowHideOp

{{routine AppShowHideOp}}

> **Our server:** answered for hiding and showing one app. As on Big Sur, an app has only its latest request, and is not told again of one that it has not taken yet. The app is told with an event of type 21, but only on the connection that registered it. An app that is not a regular one is refused with -600, and so is hiding the last one that is visible. The status is 0 when the target is unknown. 4 (hide the others) and 6 (show all) do nothing yet, with status 0.

## DequeueHideOrShowServiceReq

{{routine DequeueHideOrShowServiceReq}}

> **Our server:** answered. The latest request, also if it was taken before, each time with a new number. The lowest bit of the number is set for a hide. Before the first request the operation is 0.

## CompleteServiceReq

{{routine CompleteServiceReq}}

> **Our server:** answered. The app counts as hidden or shown from now on, by the lowest bit of the number. If the front app was hidden, the regular app with the topmost window comes to the front or, if there is no window, the one that was in front before. One that is hidden comes only if all are [inferred].
