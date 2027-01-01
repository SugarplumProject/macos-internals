# Automatic termination

## An idle app without windows turns itself into a background-only app

2027-01-01 · 20G1443 · [run] · SugarplumProject/sugarplum#155, run `native-events-20270101-020012`

TextEdit's last window was closed while the user switched to Calculator. Within about 0.1 s of losing the front, TextEdit itself told LaunchServices that its `ApplicationType` is `BackgroundOnly`, and stored `Foreground` as `LSApplicationTypeToRestore`. Around the same time it sent WindowServer `AppShowHideOp`. The process went on running. After that `launchservicesd` refused to make it the front app, with -13066 for `_LSSetFrontApplicationLong`.

This looks like the part of automatic termination that takes an unused app out of the Dock while its process stays [inferred]. TextEdit's `Info.plist` allows sudden termination; what decides was not looked at. WindowServer sets the type back: when a background-only app is to come to the front and has that key, `SetFrontProcessInternal` (`0x7fff24b348cf`) stores its value as `ApplicationType` and takes the key away, in one `_LSSetApplicationInformation` [binary].

So the type of an app is not fixed at launch, and it changes just after a front switch, not before it. Whoever keeps the types has to ask again when they matter, as WindowServer does on a Mac, or be told of changes. LaunchServices has a notification for it, `kLSNotifyApplicationTypeChanged` (0x231), to ask for with `_LSScheduleNotificationOnQueueWithBlock` and `_LSModifyNotification` [binary].
