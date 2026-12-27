# What Darling lacks

Gaps in Darling that stopped a Big Sur program. Each also shows something that macOS code relies on. All of it was seen in runs or read in Darling's source, as of the Darling commit that [Sugarplum](https://github.com/SugarplumProject/sugarplum) pins, December 2026. Some gaps may be closed by now.

## Kernel

| Missing or different | Met by |
| --- | --- |
| `MPO_TG_BLOCK_TRACKING` in `mach_port_construct` | WindowServer |
| Mach trap 95 (`mk_timer_arm_leeway`) | WindowServer. `mk_timer_arm` can stand in |
| Mach trap 11, syscalls 499 and 530 | WindowServer and its client |
| Syscall 551 (`freadlink`) | PackageKit, through Finder |
| Audit session ID is always 0 in tokens | `launchservicesd` |
| Protected segment decryption | Finder, Dock, SystemUIServer |

- **Memory entries are shared between processes, but not with a file.** A `mach_make_memory_entry_64` entry sent to a second process in a message gives both the same pages, for a new entry (`MAP_MEM_NAMED_CREATE`) and for one made over an allocated region (`MAP_MEM_VM_SHARE`, where the first process keeps its original addresses): the first process read back what the second wrote. [run] An entry made over a file-backed `MAP_SHARED` mapping is different: the second process reported the bytes present when the entry was made, but what it wrote did not reach the file (checked from Linux), and by its own report it did not see a later write to the file from Linux. [run] A read-only entry refused a writable mapping with `KERN_INVALID_RIGHT`, by the second process's report. [run] On a newer Mac, under Rosetta, the same test passed for files too, but we did not keep its output or repeat it on Big Sur. [inferred] The pinned darlingserver's source backs every entry with its own memfd, so the entry is a copy of the file's pages, not the file. Checked with [`memory_entry_probe.c`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/probes/memory_entry_probe.c) on December 21, 2026.

## libxpc

| Stub | Effect |
| --- | --- |
| `xpc_dictionary_send_reply` does nothing | Async daemon replies are lost |
| `xpc_shmem_*` | No LaunchServices shared page |
| `xpc_copy_entitlement_for_token` | Entitlement checks see nothing |

## Services and libraries

- `libquarantine`: `NSBundle` cannot load plug-ins, and clearing state omits `ENOATTR`.
- Sandbox: `sandbox_check` can return `ENOSYS`, and Apple's profiles do not apply.
- `libdirhelper` and `confstr`: no user cache directory for some processes.
- `iokitd`: `IOSurfaceRoot` rejects the limits method (`0xd`) that Big Sur's framework calls.
- No `sharedfilelistd` or `tccd`, and no `runningboardd` that serves Apple's clients.
- `accessx_np` (system call 284) is missing, and `setattrlist` refuses every call that sets a creation date. Either one makes [replacing a file](../desktop/save-and-open-panels.md#saving) through Foundation fail. [run]
- There is no HID event driver: `NXOpenEventStatus` gives 0, and the key repeat and double click times are 0. [run]
- `filecoordinationd` and `diskarbitrationd` do not understand Big Sur's clients: their messages have the format of a newer macOS. [run]
- OpenCL's compiler daemon `CVMServer` needs shared memory over XPC, which is missing. [binary] Apple's client can [compile in the process](../desktop/layers.md#accent-colored-controls) instead. [run]
- `launchd` ignores a job plist that is group-writable.
- `libsystem_containermanager` and rootless calls are missing: `container_*`, `rootless_mkdir_datavault`, `rootless_convert_to_datavault`, `sandbox_container_path_for_audit_token`, `__user_local_dirname`. Trial, AppSandbox, AppContainer and ConfigurationProfiles import them.
- Darling's MonitorPanel, ClassroomKit, AccessibilitySupport, CoreML, EventKit, ConfigurationProfiles, KerberosHelper and `libScreenReader` lack classes, data or functions that Big Sur's ControlCenter stack binds. Use Apple's copies from the cache.
- Darling's stock SkyLight stubs return without writing out-parameters. A caller that reads a count from one, as MonitorPanel does from `SLSGetNumberOfDisplayModes`, gets stack garbage.

## Debug-level os_log

- Darling's `libsystem_trace` (`os_log.c`) answers `os_log_type_enabled()` true for every level and sends every `_os_log_impl` message, debug included, to syslogd over ASL (`_os_log_debug_impl` only forwards to it). Syslogd's rules store each one in `/var/log/libtrace_messages.asl` and `.log` and the ASL store. [binary] On macOS debug-level os_log is off by default: `os_log_type_enabled(log, OS_LOG_TYPE_DEBUG)` is false and callers skip formatting the message. [binary]
- During menu tracking `launchservicesd` alone logged about 600 messages a second, 82% of them debug (libxpc connection and LaunchServices cas), and darlingserver sat at about 25% CPU and syslogd's threads at about 33%, in the path of every synchronous LaunchServices request Finder makes. Measured on December 20, 2026. [run]
- A [library that we insert](https://github.com/SugarplumProject/compat/blob/main/src/crash_trace.c) drops debug messages unless the environment has `OS_ACTIVITY_MODE=debug`. With it, 30 rapid menu clicks were done 1.9 to 2.1 s after the last one, against 2.4 to 2.7 s before. [run]
- The other `libsystem_trace` exports that take a log or type are stubs in this build: `os_log_pack_send_and_compose` and `os_log_pack_compose` return NULL, `_os_signpost_pack_send` and signposts do nothing, `os_log_pack_send` and `_os_log_internal` abort as unimplemented. `os_log_is_enabled` answers true for any level. [binary]
