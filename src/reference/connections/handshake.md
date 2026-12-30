# Handshake and session

## GetSessionPort

{{routine GetSessionPort}}

> **Our server:** answered. The relay's session port.

## GetCoreGraphicsServerVersion

{{routine GetCoreGraphicsServerVersion}}

> **Our server:** recorded. The three constants, with the relay's session port. [#116](https://github.com/SugarplumProject/sugarplum/issues/116).

## NewConnectionPort

{{routine NewConnectionPort}}

> **Apps:** Dock sent the flags (1, 0, 0) for all its connections but the main one, and (0, 0, 0) for that. Notification Center and SystemUIServer sent (0, 0, 1) for the first and (1, 0, 1) for another. Notification Center has a third with (1, 1, 1). [mac]

> **Our server:** answered. The connection id is the server's own number for the client's socket (first 65538), and no port's name. A second call on the same socket, or a request with no sender pid, gets -304. The flag words are not used.

## ConnectionGetPIDAndVersion

{{routine ConnectionGetPIDAndVersion}}

> **Our server:** answered. The pid, and 0 for the second word. An unknown connection id gets -304.

## SessionDeathWatchPort

{{routine SessionDeathWatchPort}}

> **Our server:** provisional. Returns the relay's session port, which dies with the relay, and that ends the session. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## CopySessionClientDictionary

{{routine CopySessionClientDictionary}}

> **Our server:** answered. The same 11 keys, built from the request and the configured session user.

## GetWindowServerTimebase

{{routine GetWindowServerTimebase}}

> **Our server:** answered. The constants 1 and 1.

## GetDebugOptions

{{routine GetDebugOptions}}

> **Our server:** answered. The constant 0.
