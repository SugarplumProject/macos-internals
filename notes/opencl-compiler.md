# OpenCL's compiler daemon

## CVMServer runs on Darling with two answers

2027-01-02 · 20G1443 · SugarplumProject/sugarplum#282

- There are more compilers than one: `CVMCompiler` exists for LLVM 3.2 (the one for the CPU), `3425AMD` and `3600`, each with a launchd agent, and with a second one whose label ends in `_1`. The server picks the agent by the LLVM version and by an instance number of 0 or 1. When it uses instance 1 is not known. [binary]
- The server calls `xpc_connection_set_target_uid` to reach the agent of the user. In Darling that does nothing, and it works because there is only one agent. [run]
- A compiler that is killed comes back at the next kernel, after about 8.5 s, which is probably launchd's delay before it starts a job again. [run] [inferred]
- A server that is killed while an app is connected: the app's next kernel fails with `CVMS_ERROR_INVALID_CONNECTION`, and a new app works. Whether a Mac's client connects again is not known. [run]
- A server that gets SIGTERM while two apps are connected, which then leave at the same moment, often crashes (5 of 8 tries, and once as a test's session was shut down). `XPC_ERROR_TERMINATION_IMMINENT` already made its handler clear the context of the connection, and with `XPC_ERROR_CONNECTION_INVALID` the handler reads that context again. It does no harm: the server is ending anyway, and the next one works. With one app it exits before that, and apps that leave without a SIGTERM do not crash it (0 of 5). Whether it happens on a Mac is not known. [run] [binary] [inferred]
