# Backing

[Window backing](../formats/sequences.md#window-backing) describes how these four routines fit together.

## GetWindowBackingInfo

{{routine GetWindowBackingInfo}}

> **Our server:** answered. Makes a 4096-byte page on first use; the generation starts at 1. Only the owner gets it, otherwise 1000: the port handle belongs to the owner's connection.

## GetWindowBackingPort

{{routine GetWindowBackingPort}}

> **Our server:** answered. Makes the memory on first use and again after the pixel size changes, in whole pages. Only the owner gets it. At most 16 MiB for a window and 64 MiB for a connection; past that, or for a window without a size, 1000.

## SynchronizeWindowBackingStore

{{routine SynchronizeWindowBackingStore}}

> **Our server:** answered. Replies at once: the relay has copied the rows of earlier flushes before it passes the reply on.

## FlushRegion

{{routine FlushRegion}}

> **Our server:** answered. Copies the rows that the region covers and publishes them as the window's frame. Ignored for a window the sender does not own, that has no backing, or whose frames come from the readback library. Whether the client scales the region at a resolution above 1 is not known, so the rows cover both readings.
