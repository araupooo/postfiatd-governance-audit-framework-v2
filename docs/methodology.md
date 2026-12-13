# Methodology

## Pinned source

All source claims are against postfiatd commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. Line numbers were read with `grep -n` / `sed -n` on a local
checkout of that commit — never from a web rendering of the file —
and are re-asserted mechanically: `scripts/pinned_inventory.py`
checks that each of the 32 cited ranges contains its expected
substring and records excerpt SHA-256, file SHA-256, file size, and
git blob SHA-1 in `outputs/pinned-inventory.json`. CI regenerates
the inventory from a fresh checkout of the pinned commit and diffs
it, excluding only `files_scanned` (checkout contents vary).

## Simulator

`scripts/simulator.py` is a deterministic, stdlib-only vote-math
model. Rules and their sources are listed in its docstring and in
`docs/control-inventory.md`. Virtual time: 4 s ledger close, flag
step every 256 ledgers (1024 s). Trusted validations received are
modelled as the online trusted count. Majority gain/loss and
enablement are evaluated at flag steps; enablement requires the
majority to have held for 14 days at a flag step. Quorum is
`max(ceil(0.67*effective_unl), ceil(0.60*unl))`, computed in exact
rationals (the C++ uses `0.67f`; values agree at the UNL sizes used,
35 and 34, where both give 24 and 23).

Not modelled: TrustedVotes expiry timing, consensus rounds,
transaction flow and fee accounting at runtime, publisher-list
fetching, negative-UNL voting rounds, exclusion application, and
amendment-blocked validator dynamics. Controls depending on those
(C04, C05, C07, C08, C11, C12, C16, C17) are OBSERVED from source;
C13 is PARTIAL for the same reason.

A full quorum outage (online < quorum) is deliberately not used to
claim amendment progress: a halted chain closes no flag ledgers, so
majority state cannot advance on-ledger. S1 keeps quorum satisfied
(27 online, quorum 24) precisely so the minority-enablement result
does not depend on virtual-time evaluation during a halt.

## Absence checks

`scripts/pinned_checks.py` searches stated trees with stated terms
and prints hit counts and files scanned; it exits 2 (UNTESTABLE)
when the pinned source is absent instead of passing vacuously.
Absence claims are bounded to exactly those trees and terms.

## Determinism and digests

Scenario outputs contain no timestamps, randomness, or host paths.
Two consecutive runs are byte-identical; CI reruns the simulator and
controls builder into a temp directory and diffs against committed
outputs. `manifest.json` carries a `primary_digest` over its sorted
per-file digests; `SHA256SUMS` covers all files except itself and
`outputs/run_all.log`. The fresh-copy transcript
(`outputs/fresh-clone-reproduction.log`) is excluded from
`manifest.json` because it records the manifest digest.
