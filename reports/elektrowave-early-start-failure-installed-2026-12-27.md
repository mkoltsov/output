# Elektrowave early-start failure hook — installed

Verified on 27 December 2026.

**Status: installed and loaded.** The early-start failure reporter now runs through a separate, SDK-free systemd OnFailure service attached by an additive worker-unit drop-in.

The existing worker release, main service file and timer file remain byte-identical. Deployment reloaded systemd configuration; it did not restart the worker, enable/start the timer, reseed delivery history, change credentials or modify generation/publishing services.

## Verification

- 20 focused offline tests passed, including the actual worker run/main bodies with isolated failures at package verification, approval, observation-root checks and telemetry initialization.
- Six target systemd scenarios passed before deployment: ordinary failure, missing executable, interruption, timeout, missing working directory and success.
- Target systemd unit verification passed.
- Installed reporter and job-health API source hashes matched the reviewed bytes.
- The actual installed reporter CLI passed a success/no-op check under the intended sandbox. The production health metric remained unchanged.
- Systemd reports the failure hook loaded on the worker. Its existing timer remains enabled and active/waiting.

## Reporting scope

The fallback uses the established observability job-health metric consumed by the automation failure snapshot and Morning Digest. The actual consumer functions recognised the isolated canary failure. It works independently of telemetry SDK initialization.

No production failure was injected, and no live failure notification or scheduled-collector ingestion is claimed from this deployment. The fallback does not write SDK failure history. Reporting still depends on systemd being able to start the handler and metric storage remaining writable.

Deployment seal: `1f530bfbba6fff9edb4bab2164442bb8706848f5517fff229a924738aff1ae99`.

The earlier [candidate review](elektrowave-early-start-failure-review-2026-12-27.md) remains historical pre-installation evidence.
