# Structural and tracking regions

A structural region is an area of a window that the server watches for the client, such as a tracking area. The client reserves a range of ids, then makes regions with ids from it.

## ReserveStructuralRegionIDRange

{{routine ReserveStructuralRegionIDRange}}

> **Our server:** answered. Ranges never overlap. At most 16,384 ids per connection.

## AddStructuralRegionOfType

{{routine AddStructuralRegionOfType}}

> **Our server:** stored. The same checks with the same statuses, and 1000 also for a shape over the size limit or more than 4096 regions per connection. It cannot tell whether a layer context exists, because the readback library takes those over in the app, so it accepts any. Events do not use the regions, and the word at 76 is not read.

## StructuralRegionSetShape

{{routine StructuralRegionSetShape}}

> **Our server:** stored.

## StructuralRegionSetEventMask

{{routine StructuralRegionSetEventMask}}

> **Our server:** stored.

## StructuralRegionSetClippedByWindow

{{routine StructuralRegionSetClippedByWindow}}

> **Our server:** stored.

## TrackingRegionSetIsEnabled

{{routine TrackingRegionSetIsEnabled}}

> **Our server:** stored.

## TrackingRegionSetForceConfig

{{routine TrackingRegionSetForceConfig}}

> **Apps:** Finder sends it in our runs on Darling. [run] Finder calls it for a few of its regions. [mac]

> **Our server:** provisional. Checked with the same statuses and then dropped, like SetPressureConfigurationOverride: there is no such trackpad. It does not tell tracking regions from other structural regions.

## RemoveStructuralRegion

{{routine RemoveStructuralRegion}}

> **Our server:** stored. Removes the stored region.
