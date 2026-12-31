# Fonts

## The font daemon, and what an app does without it

2026-12-31 · 20G1443 · [run] and [binary] · SugarplumProject/sugarplum#60

Apps look fonts up through `fontd`, in the `Support` folder of `ATS.framework`, over NSXPC with the service `com.apple.fonts`. If nobody answers, the app logs `XType: unable to make a connection to the font daemon!` and "falling back to local fonts", and does the work itself [run]. In Finder that was about 210 ms of the main thread during the first two seconds of quick clicks in the menus [run].

Apple's `fontd` runs on Darling as a launchd job of the user, with Big Sur's libraries. What it needed [run]:

- SQLite writes its database with `guarded_pwrite_np` (system call 486), which Darling lacks. A library that answers with `pwrite` was enough.
- It asks `fontworker`, in the same folder, over `com.apple.FontWorker`. That needs a job too.
- If its own database has no fonts, it uses `fontregistry.readonly` in the resources of `ATS.framework`, which lists the system's fonts.
- `/Library/Fonts` has to exist, or it logs an invalid URL and goes on.

Finder then connects, and the messages are gone. After 30 quick clicks its menus were 1045 to 1233 ms behind with the daemon and 1165 to 1433 ms without, in four runs each, in turns [run]. The ranges overlap, so the gain is likely but not proven.

Apple's jobs are both LaunchAgents: `com.apple.fontd.useragent.plist`, whose label is `com.apple.xtyped`, with the services `com.apple.fonts` and `com.apple.fonts.atsbridge`, and `com.apple.FontWorker.plist` with `com.apple.FontWorker` and `com.apple.FontWorker.ATS` [binary]. The runs above had a job with guessed services instead, and two runs with Apple's own gave 1023 and 1291 ms [run].

`fontd` keeps its database, `fontregistry.user`, in `com.apple.FontRegistry` in the user's cache folder, for which it asks `confstr` [run]. If that has no answer, the database ends up at the root of the disk.
