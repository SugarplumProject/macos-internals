# The shared cache and libobjc

## libobjc needs the selector table of its own cache

2026-12-27 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#131

The cache has a table of every selector in its libraries. libobjc's `__objc_opt_ro` section starts with a header that says how far away the table is: 1.6 GB in Big Sur, far outside the section, so a check against the section's end would reject it [run]. The table's header has a version: 15 in Big Sur, 16 in later systems, with another layout [binary]. libobjc asks libdyld for a selector with `_dyld_get_objc_selector`, before it makes one of its own.

Darling's libdyld learned to read version 16 and stopped reading 15. The first Objective-C call in every process then failed with `+[OS_os_log class]: unrecognized selector`, although `NSObject` has that method [run]. The method lists in the cache point at the strings of the table, and selectors are compared by address. So a selector that libobjc registers itself is a different one with the same name [inferred]. With a lookup in the version 15 table the same programs run [run].

## A weak library that is there but does not fit is worse than none

2026-12-27 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#131

Big Sur's CoreAudio links AppServerSupport weakly, WebCore links NetworkExtension weakly and CoreImage links GraphVisualizer weakly [binary]. Calculator and TextEdit run without all three [run]. Once Darling had its own AppServerSupport, both ended at launch, because it expects `NSError` in CoreFoundation, and in Big Sur the class is in Foundation [run]. Apple's AppServerSupport needs `_launch_job_routine`, `_launch_job_routine_async` and `_xpc_service_routine` from libSystem, and NetworkExtension needs the `NEHelper` functions [binary].

An empty library at the same path works like a missing one for a weak import, which is then null [run]. It does not for a library that is opened by name: LaunchServices opens MobileInstallation, takes the success for proof that the functions are there, and calls a null pointer. `lsd` then crashed at every start, 14 times in one run [run]. A file that is no library at all makes both cases fail cleanly [run].

## Libraries from the cache need all their functions at launch

2026-12-27 · 20G1443 · [run] · SugarplumProject/sugarplum#131

The dyld that takes single libraries from the cache binds all their strong imports when the program starts. One missing function ends the program, even if nothing would ever call it. LoggingSupport needs `_os_trace_getxattr_at`, which Darling's libsystem_trace lacks. A stand-in that always fails was enough for Finder [run].
