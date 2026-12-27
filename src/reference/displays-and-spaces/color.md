# Color

## CopyColorSpace

{{routine CopyColorSpace}}

> **Our server:** recorded. The two recorded plists, and what clients gave [RegisterColorSpace](#registercolorspace). Any other id gets -304. [#112](https://github.com/SugarplumProject/sugarplum/issues/112).

## RegisterColorSpace

{{routine RegisterColorSpace}}

> **Our server:** answered. The recorded plists keep their ids; any other gets a small id of our own, which is provisional ([#108](https://github.com/SugarplumProject/sugarplum/issues/108)). At most 64 color spaces and 1 MiB for the session, never freed. A plist it cannot read, or one past a limit, gets 1000.
