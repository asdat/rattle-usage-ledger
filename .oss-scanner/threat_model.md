# Threat model: Rattle Usage Ledger

A metering kernel (`usage/src/lib.rt`) that turns cumulative usage reports from one source into deltas. A finishing report seals the stream. It has no I/O, storage or network code. It is a research prototype.

## In-scope code

- `usage/src/lib.rt`: the Rattle kernel and its contracts. Main target.
- `proof/verify.py`, `proof/source.py`, `proof/mir.py`: the independent specification and the two symbolic interpreters. A soundness gap here is a finding.
- `check.sh`, `compile.sh` (if present), `tests/mutations.py`, `tests/*.txt` and `tests/*.expected`: the pipeline that strips contracts, compiles checked MIR and compares outputs.
- `replay.rs`: the example host. In scope only for parsing and for keeping exactly the state the kernel returns.
- `usage/proofs/Lib.antt`, `usage/BUILD.bazel`, `native.sh`: the native AnTT proof wiring.

## Adversarial inputs

- Every report field of `step`: `source`, `seq`, `reading`, `finish`, any u64. Reports come from metering sources and may be delayed, duplicated or forged in value.
- Any u64 stream state.
- Report lines and the stream key of the example host `replay.rs`.

The host is trusted to pass back the state the kernel returned and to serialize calls. Within that model, an attacker controls every command field.

## Properties that must hold

- Deltas: every accepted delta equals the increase in the stored total, so deltas sum to the latest accepted reading.
- Replay: a report needs a sequence above `last`; duplicates and reordered reports are rejected.
- Identity: only the configured nonzero stream key is accepted. Finality: a sealed stream rejects every update.
- Monotone totals, atomic rejection and no overflow on any u64 input.

## Out of scope

- Authentication and authorization of callers, roles and agents. Every README makes the host responsible for this; the kernel trusts the values it is given.
- Storage, crash recovery, concurrency and serialization of transitions. The host must serialize calls and commit every returned field atomically; two workers reading stale state can break the global invariants by design.
- Bugs in the upstream Rattle compiler, AnTT, rustc or Z3. Report those upstream (https://github.com/anthropics/rattle). A bug in this repository's own checkers (`proof/*.py`, `check.sh`, `compile.sh`, `tests/mutations.py`) that lets a wrong kernel pass *is* in scope.
- The GitHub workflows that bootstrap the compiler (hours of CPU on hosted runners) and their runtime cost.
- Behaviour the README documents as a limitation, unless the code does something different from the documentation.
- Counter resets and provider authentication, which the README excludes. Reusing a stream key after losing its state.

## Severity rubric

- **Critical:** Accepted deltas whose sum differs from the latest accepted reading (double counting or lost usage).
- **High:** A duplicate, reordered or post-seal report accepted, a report for another stream key accepted, a reading below the total accepted, a rejected report that changes state, or a reachable overflow or panic. A checker bug that lets such a kernel pass `./check.sh`.
- **Medium:** A valid newer report rejected.
- **Low:** Documentation mismatches; crashes of the example host on malformed input.

## Useful proof-of-concept types

- A Rust test that includes the contract-stripped kernel (`include!("build/usage.rs")`, produced by `./compile.sh` or `./check.sh`) and asserts on a concrete input tuple.
- A stdin transcript for the example host (`build/replay STREAM < reports`) and the output line that violates the README.
- A Z3 model: a satisfying assignment for the negation of a property in `proof/verify.py`, or a property that is missing and the model that breaks it.
- A deliberately broken kernel that `./check.sh` still accepts (a missing case in `tests/mutations.py`). This demonstrates a checker soundness gap.

Run the suite offline with `docker build -f .oss-scanner/Dockerfile -t oss-rattle-usage-ledger . && docker run --rm --network none oss-rattle-usage-ledger`.
