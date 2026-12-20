# Rattle Usage Ledger

[![Native Rattle](https://github.com/asdat/rattle-usage-ledger/actions/workflows/native.yml/badge.svg)](https://github.com/asdat/rattle-usage-ledger/actions/workflows/native.yml)
[![Symbolic checks](https://github.com/asdat/rattle-usage-ledger/actions/workflows/check.yml/badge.svg)](https://github.com/asdat/rattle-usage-ledger/actions/workflows/check.yml)

A stream reports 1,200 units twice, then closes at 3,200. The accepted increments are 1,200 and 2,000. The duplicate contributes zero. A late report cannot reopen the stream.

## Reporting rule

Pass a positive stream key on the command line. Each stdin line contains `source sequence cumulative_reading finish`. Start with last sequence, total and seal all zero.

- The core receives the configured key, last sequence, total and seal followed by the four report fields. It returns the new sequence, total, seal, delta and an acceptance flag.
- Only a matching source with a newer sequence, nondecreasing reading and finish flag 0 or 1 can update an open stream. Gaps are allowed. A new sequence may close at the same reading with zero delta.
- Each accepted delta equals the increase in the stored total. Starting from zero, the sum of deltas therefore equals the latest accepted reading. Rejections preserve state. A nonzero seal blocks every future update.

The host must authenticate sources and commit the state and delta together in order. Never reuse a stream key after losing its state. This model assumes cumulative readings in a single unit. It does not reconcile resets or authenticate provider data.

## Run the example

Use Rust 1.92.0 on a Unix shell. The CLI runs the executable subset of the [Rattle function](usage/src/lib.rt) with contracts stripped and overflow checks enabled.

```sh
./compile.sh
rustc --edition 2024 -C overflow-checks=yes replay.rs -o build/replay
build/replay 42 < tests/demo.txt
```

[Sample input](tests/demo.txt) · [Expected output](tests/demo.expected)

## Inspect the evidence

1. [Native Rattle](.github/workflows/native.yml) builds the original source with AnTT on changes to the core or its proof files. Inspect the ten postconditions and the [proof module](usage/proofs/Lib.antt). To reproduce on a configured Linux runner, set RATTLE_HOME to a bootstrapped Rattle checkout and run `./native.sh`.
2. [Symbolic checks](.github/workflows/check.yml) compare the source and checked Rust MIR across all u64 arguments. [Z3 queries](proof/verify.py) search for arithmetic errors, contract violations, disagreements between the two representations and deviations from a separate specification. An unknown result fails the job. Download the MIR and SMT-LIB files from the workflow run.
3. [Reference tests](tests/reference.rs) exercise a finite boundary grid. [Mutation tests](tests/mutations.py) require a counterexample for each deliberately broken implementation. See the [expected transcript](VERIFICATION.txt).

```sh
python3 -m venv build/venv
build/venv/bin/pip install z3-solver==4.15.4.0
PYTHON=build/venv/bin/python ./check.sh
```

The proof target is the pure decision function. The CLI, storage, network and host integration are outside the proof. The symbolic path trusts the restricted interpreters, rustc and Z3. Rattle is a research preview.

[Token Meter](https://github.com/asdat/rattle-token-meter) · [Quota Pool](https://github.com/asdat/rattle-quota-pool) · [All projects](https://github.com/asdat/awesome-rattle) · [Apache 2.0](LICENSE)
