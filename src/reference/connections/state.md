# Connection state

## GetConnectionProperty

{{routine GetConnectionProperty}}

> **Our server:** answered. The stored value, or empty. A connection id other than the sender's gets 1000.

## SetConnectionProperty

{{routine SetConnectionProperty}}

> **Apps:** Calculator and SystemUIServer set `kSLMenuBarTrackingIsActive`. [mac]

> **Our server:** stored. Read only by [GetConnectionProperty](#getconnectionproperty). At most 64 properties per connection, 4096 bytes each.

## SetConnectionNotifyInterests

{{routine SetConnectionNotifyInterests}}

> **Our server:** stored. A list that is not the kept one with one kind more or less gets 1010, as on Big Sur. They decide who is woken for a [broadcast](../events/choosing.md#postbroadcastnotification) or for a notification about a [status item](../formats/events.md#status-item-events). The server sends no other notification yet.

## PackagesEnableConnectionWindowModificationNotifications

{{routine PackagesEnableConnectionWindowModificationNotifications}}

> **Our server:** stored. Any byte but 0 turns them on. Replies 1; no notification is sent yet.

## PackagesEnableConnectionOcclusionNotifications

{{routine PackagesEnableConnectionOcclusionNotifications}}

> **Our server:** stored. Any byte but 0 turns them on. Replies 0; no notification is sent yet.

## SetUniversalOwner

{{routine SetUniversalOwner}}

> **Our server:** stored. The first connection to ask is the universal owner until it closes. The entitlement is not checked. It may change the windows of every app, as Dock does to minimize one, but not release them or make status items of them.

## SetAuxConn

{{routine SetAuxConn}}

> **Apps:** Dock, Notification Center and SystemUIServer send it, for the connections they open after the first. [mac]

> **Our server:** stored, with the statuses above. The connection then belongs to the application.

## ConnectionSetSpinning

{{routine ConnectionSetSpinning}}

> **Apps:** TextEdit sends it in our runs on Darling. [run]

> **Our server:** stored. Nothing uses it: the compositor has no wait cursor.

## DisableUpdateForConnection

{{routine DisableUpdateForConnection}}

> **Our server:** stored. Only counted: drawing is not held back, and `begin_transaction` is not read.

## ReenableUpdateForConnectionSync

{{routine ReenableUpdateForConnectionSync}}

> **Our server:** stored. Lowers the count of [DisableUpdateForConnection](#disableupdateforconnection) and has the relay signal the semaphore at once, because drawing is not held back. The first port and the seed are not used.
