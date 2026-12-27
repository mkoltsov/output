# Elektrowave early-start failure review — 27 December 2026

**Status: fix implemented and tested as a candidate; not activated.**

- **Finding:** worker package verification, approval, observation-root checks and telemetry initialization can fail before the worker's telemetry error handler. The installed unit has no independent failure hook.
- **Severity:** Medium, missing error reporting (CWE-778).
- **Affected location:** the worker startup path and its systemd service boundary.
- **Impact:** an early failure can remain visible only in the journal instead of reaching the standard automation failure snapshot and Morning Digest route.
- **Resolution:** a separate, SDK-free systemd OnFailure reporter records failures through the established observability job-health API. It never reports success or clears an existing failure.
- **Validation:** 20 focused offline tests passed, including the actual worker run/main function bodies with failures injected at all four early stages. Six target systemd scenarios passed: ordinary failure, missing executable, interruption, timeout, missing working directory and success. Both proposed units passed target systemd verification.

The target handler recorded the failures without loading the telemetry SDK. Interruption preserved the failure count; success invoked no handler and left the metric unchanged. The actual snapshot and Morning Digest consumer functions recognised the isolated test failure.

**Limits:** validation used private test metrics, not production metrics. No scheduled collector was forced and no notification was sent. This fallback writes standard job health, not SDK failure history. Production activation and a live scheduled-collector check remain separate rollout steps. The installed worker unit remained byte-identical and its timer remained active.

Review seal: `68dc6c2c8316b00bf586630ee08712a5d9be0de0501b0c5427922810944649fb`.
