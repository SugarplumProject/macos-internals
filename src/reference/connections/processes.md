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

> **Our server:** answered. Activates the app, brings all its windows forward if `options` has 0x100 (on a Mac the app is told to), and queues its [activation events](../formats/events.md#event-stream), which wait until LaunchServices [has been told](../../desktop/activation.md#what-launchservices-has-to-know). An unknown psn gets -600.

## GetNextToFrontProcess

{{routine GetNextToFrontProcess}}

> **Apps:** Dock, Finder, TextEdit and Calculator ask for it, mostly as an app quits. [run]

> **Our server:** answered. The app that was in front last, of those still connected. It does not know which apps are hidden or are UI elements, and leaves out an app that was never in front.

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

> **Our server:** stored. Queued for the target (at most 256; the next is refused with -600), and status 0 when the target is unknown, as on Big Sur. The target is not woken. 7 reaches it as 3; every other operation is queued for the named process as it is, which is not what Big Sur does with 4, 5, 6 and unknown numbers.

## DequeueHideOrShowServiceReq

{{routine DequeueHideOrShowServiceReq}}

> **Our server:** stored. The oldest queued request, or zeros when there is none. An operation of 7 is delivered as 3 and one of 2 as 2; any other is passed on unchanged and logged. The ids count up by one, so a hide has no mark.

## CompleteServiceReq

{{routine CompleteServiceReq}}

> **Our server:** stored, in name only: it keeps nothing, as dequeueing already removed the request.
