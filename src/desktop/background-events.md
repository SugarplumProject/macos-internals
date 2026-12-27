# Background events

An app can ask WindowServer for pointer and button events while the pointer is over a region, whichever window is there. The Dock uses it for hot corners and to learn that the pointer reached its shape. The message is [SetBackgroundEventMaskAndShape](../reference/events/choosing.md#setbackgroundeventmaskandshape).

- `SLSSetBackgroundEventMaskAndShape(int32 cid, uint32 mask, CGSRegionRef shape)` returns 0. The shape may be NULL, which leaves the connection with no shape. Call sites pass masks such as `0x302` (left mouse down, entered, exited), `0x300`, `0x400005f`, runtime values, and 0 to clear. [binary]
- `SLSSetBackgroundEventMask(int32 cid, uint32 mask)` changes only the mask, for example to `0xffc01cfe` or 0, and keeps the shape. Both send [one message](https://github.com/SugarplumProject/skylight-protocol/blob/main/definitions/routines/events/SetBackgroundEventMaskAndShape.toml), in which a byte says whether the shape is set: WindowServer keeps the shape it has for 0, and for 1 takes the one in the message or none. A zero mask does not forget the shape. `SLSGetBackgroundEventMask(int32 cid, uint32 *mask)` writes the mask through a 4-byte out pointer. [binary]
- Mask bit n is `CGEventType` n: 1 and 2 left down and up, 3 and 4 right, 5 moved, 6 and 7 left and right dragged, 8 entered, 9 exited, 25 and 26 other down and up, 27 other dragged. [binary]
- Region coordinates are global screen points from the top left, like the regions of `SLSNewWindow`. `CGSRegionEnumerator`, `CGSNextRect` (NULL at the end) and `CGSReleaseRegionEnumerator` list the rectangles. [binary]
- A connection without a shape gets the events of the whole screen. HIToolbox counts on it for menu tracking: it calls `SLSSetBackgroundEventMask(cid, 0x24000fe)` on the press and sets 0 at the end, and never a shape. [inferred]

> **Our server:** keeps a mask and a shape for each connection, by the rules above. An empty shape, which is not the same as none, is nowhere. The rest is our choice, not something seen on macOS: while the pointer is inside, an event that the mask has is sent only if the window under the pointer is not the app's own, so the app never gets one event twice. A shape that is set while the pointer is inside it sends entered at once. While the app has an open menu, moves are for the menu's window. [inferred]

Under Darling the Dock only called the shape form, hundreds of times during a hover sweep, and Calculator read the mask at startup. [run]
