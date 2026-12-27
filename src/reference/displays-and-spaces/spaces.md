# Spaces

## GetSpaceManagementMode

{{routine GetSpaceManagementMode}}

> **Our server:** answered. The constant 1.

## CopySpaces

{{routine CopySpaces}}

> **Our server:** answered. Of the mask, only bits 2 and 3 count, and a mask with neither selects what bit 2 does.

## CopySpacesForWindows

{{routine CopySpacesForWindows}}

> **Our server:** answered, with the mask as in [CopySpaces](#copyspaces). So a request with mask 0x40007 gets a Space where Big Sur sent none in four of the five samples.

## SpaceCopyName

{{routine SpaceCopyName}}

> **Our server:** answered. A Space that was given no name has an empty one.

## SpaceGetType

{{routine SpaceGetType}}

> **Our server:** answered.

## SpaceCopyManagedShape

{{routine SpaceCopyManagedShape}}

> **Our server:** answered, with the whole display for every Space.

## ManagedDisplayGetCurrentSpace

{{routine ManagedDisplayGetCurrentSpace}}

> **Our server:** answered. It knows the one display, by its own UUID or as the main one.

## ManagedDisplayCurrentSpaceAllowsWindow

{{routine ManagedDisplayCurrentSpaceAllowsWindow}}

> **Our server:** provisional. 1 for every window that exists, also one with tag bit 42.

## ManagedDisplaySetRoleWindow

{{routine ManagedDisplaySetRoleWindow}}

> **Our server:** stored, in the session's state that both protocols share. Nothing uses it yet.

## EnsureSpaceSwitchToActiveProcess

{{routine EnsureSpaceSwitchToActiveProcess}}

> **Our server:** provisional. Does nothing. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## ReassociateWindowsSpacesByGeometry

{{routine ReassociateWindowsSpacesByGeometry}}

> **Our server:** provisional. Changes nothing: there is one display, and it shows one Space.

## SpaceCreate

{{routine SpaceCreate}}

> **Our server:** answered, for a Space of the connection. One without option bit 0 gets 1000 and a warning, because no client was seen asking for it. So do a type that we do not know, a name over 4096 bytes, and a 65th Space of one connection.

## SpaceDestroy

{{routine SpaceDestroy}}

> **Our server:** answered, with the statuses above.

## ShowSpaces

{{routine ShowSpaces}}

> **Our server:** stored. No effect: a window that is ordered in is drawn whether its Space is shown or not.

## AddWindowsToSpaces

{{routine AddWindowsToSpaces}}

> **Our server:** stored. A window that does not exist is passed over too.

## CopyManagedDisplaySpaces

{{routine CopyManagedDisplaySpaces}}

> **Our server:** answered. The Spaces of connections are not in the list.

## SetPreferencesForWorkspaces

{{routine SetPreferencesForWorkspaces}}

> **Our server:** stored. No effect.

## SetNotificationConnectionForWorkspaces

{{routine SetNotificationConnectionForWorkspaces}}

> **Our server:** stored. No effect: the connection is told nothing.
