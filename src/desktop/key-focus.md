# Key focus

How a process that is not the front one gets the keys, for example while its status item's menu is open. The rules are from SkyLight's server code [binary], the use and the events from the `status-items` [recording](../reference/reading.md#samples-and-words) [mac].

- **Who takes it.** SystemUIServer and ControlCenter do, when a status item of theirs opens a menu or a panel (`SLPSStealKeyFocusReturningID`), and give it back when it closes (`SLPSReleaseKeyFocusWithID`). The options were `0xc80` and `0x80`. [mac]
- **A stack per session.** An entry is a connection with one or more instances, each with an id and its options. Ids start at 101. Keys and modifier changes go to the connection at the head, and to the front app when there is none. A second taker goes on top. [binary]
- **Taking.** The front process gets status 1010 if nobody has the focus, since it has the keys already. A head without option `0x80` is dropped when another connection takes the focus; one with it stays below and gets the keys back later. [binary]
- **Giving back** takes only the id, and the server does not check whose it is. [binary]
- **Losing it.** A change of the front process, or a left press in a window of another process, clears the entries from the head down to the first with option `0x800`. A head with that option keeps the focus. A press in a window with tag bit 9, 15 (avoids activation) or 16 (prevents activation) changes nothing. [binary]
- **What the apps are told:** events of type 21, with the kind in field 64. `0x4000`: another process took the keys (its serial number is in field 67, its pid in field 73, and field 69 says whether the typing focus went too). `0x8000`: they are back. `0x1000`: a taker was displaced. `0xf105`: typing focus gained or lost (field 69), unless option `0x400` was given. [binary]
- **`SetNotifications` chooses them.** The word is a mask of these kinds: a kind below `0xf100` is its own bit, and one from there up is bit `0x10000 << (kind - 0xf100)`. That explains the `0xd000` and then `0x20d000` every AppKit app sets at launch: `0x8000`, `0x4000`, `0x1000` and `0xf105`. [binary]
