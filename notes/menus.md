# Menus

## What an app asks about Spaces while a menu is open

2026-12-31 · 20G1443 · [run] · SugarplumProject/sugarplum#60

In Calculator, while menus are clicked through quickly, the most frequent questions to WindowServer come as a pair: `SLSManagedDisplayGetCurrentSpace`, then `SLSSpaceGetType` for the Space it gave. Before them is `SLSCopyDisplayUUID`, and after them mostly `SLSGetWindowBounds` and the bounds of the display. A whole run of the test had about 1,100 of each. HIToolbox probably wants to know whether the Space is a full screen one, where the menu bar behaves differently [inferred].

SkyLight does not keep the answers, so each one is a round trip. On Darling with our server one takes 0.25 ms in the middle. Compared with a Mac, the two cost about 10 of the 27 ms that Calculator loses for each menu, and `SLSDeviceLock` about 5 more.

The app cannot be told to ask less. What could help is a library in the app that keeps both answers until the Space changes, or an answer in memory that the server shares, as it is for the refresh timing. Either needs a reliable sign that the answer is old. Nothing of this has been tried.
