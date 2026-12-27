# Spaces

A Space is one of the desktops that you switch between in Mission Control. The messages are in the [reference](../reference/displays-and-spaces/spaces.md).

- WindowServer keeps the state and Dock manages it. [inferred]
- Management mode 1 is "displays have separate Spaces", the Big Sur default. Space types: 0 user, 2 system, 4 full screen, and 3 for a Space that a connection made and that goes with it. [binary]
- The reconstructed `CGSSpaceMask` uses bits 0, 1, and 2 for current, other, and user Spaces, plus bit 16 for visibility. [inferred] Hammerspoon passes the combined low three bits to `SLSCopySpacesForWindows`. On Big Sur bit 3 selects the Spaces that belong to a connection, such as Dock's, which no other bit does; a mask needs one of bits 0 and 1 and one of bits 2 and 3 to select anything. [mac] [binary] [CGSSpace.h](https://github.com/NUIKit/CGSInternal/blob/master/CGSSpace.h) · [Hammerspoon Spaces implementation](https://github.com/Hammerspoon/hammerspoon/blob/master/extensions/spaces/libspaces.m)
- Dock creates two Spaces at launch with `SLSSpaceCreate(cid, 1, dictionary)`, which returned 7 and 8. [mac]
- `SLSCopyManagedDisplaySpaces` returns, per display, `Display Identifier` (the display UUID string), `Current Space` and `Spaces`. Each Space has `ManagedSpaceID`, `id64`, `type`, `uuid` and `wsid`. [binary] [run]
