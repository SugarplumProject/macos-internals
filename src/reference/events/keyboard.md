# Keyboard and hot keys

## SetSymbolicHotKeyWithOption

{{routine SetSymbolicHotKeyWithOption}}

> **Our server:** stored. At most 256 per connection. No hot key is sent yet.

## IsSymbolicHotKeyEnabled

{{routine IsSymbolicHotKeyEnabled}}

> **Our server:** answered. 1 up to 0xbd, unless a client has turned the hot key off with [SetSymbolicHotKeyEnabled](#setsymbolichotkeyenabled). Big Sur may start with some of them off, which is not known.

## SetSymbolicHotKeyEnabled

{{routine SetSymbolicHotKeyEnabled}}

> **Our server:** stored. The two routines above answer from it. No hot key is sent yet, so turning one off has no other effect, and no notification is sent. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## GetSymbolicHotKeyRepresentation

{{routine GetSymbolicHotKeyRepresentation}}

> **Our server:** answered. It has the defaults of the 16 ids that recorded clients ask for, here and in the two routines below; any other id up to 0xbd gets 1000 and a warning in the log. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## GetSymbolicHotKeyValue

{{routine GetSymbolicHotKeyValue}}

> **Our server:** answered, from the defaults of [GetSymbolicHotKeyRepresentation](#getsymbolichotkeyrepresentation).

## GetSymbolicHotKeyValuesAndStates

{{routine GetSymbolicHotKeyValuesAndStates}}

> **Our server:** answered, from the defaults of [GetSymbolicHotKeyRepresentation](#getsymbolichotkeyrepresentation), all on but those that [SetSymbolicHotKeyEnabled](#setsymbolichotkeyenabled) turned off. For 0xa4 the character is 0, because our default is not the changed value of the reference VM.

## SetHotKey

{{routine SetHotKey}}

> **Apps:** Calculator registers Control-F4 and Control-F6 while a menu is open. In another recording an app also registers Control-F2. [mac]

> **Our server:** stored. At most 256 per connection, then 1000. No event is sent for one yet, and 1010 and 1011 are never answered.

## RemoveHotKey

{{routine RemoveHotKey}}

> **Our server:** stored: it forgets the hot key.

## SetKeyTranslationTable

{{routine SetKeyTranslationTable}}

> **Our server:** stored, one table for the session as Apple's, and used for the characters of every key event. The table's outline is checked when it arrives, and one that fails leaves the session without a table. Damage deeper inside is found by the first key that reaches it, which drops the table. Both log a warning. At most 64 KiB. Differences from Apple's: a key with no output has 0 in fields 77 and 78, where Apple's sends uninitialized memory; and with no table at all, some Control and Command with Caps Lock combinations may give other characters, because Apple's has a separate Control map. [binary]

## RegisterForKey

{{routine RegisterForKey}}

> **Our server:** stored, with the statuses above. No special key is ever pressed.

## ExitSpecialKeyMode

{{routine ExitSpecialKeyMode}}

> **Apps:** Dock sends it as the app switcher closes. [mac]

> **Our server:** provisional. Status 0 and no effect.

## SetGlobalHotKeyOperatingMode

{{routine SetGlobalHotKeyOperatingMode}}

> **Our server:** stored. No effect.
