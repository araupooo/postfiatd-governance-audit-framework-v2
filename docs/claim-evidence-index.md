# Claim-evidence index

Pinned postfiatd commit: `0085a1ff885d6a446369cf73a4430f75af22be55`. Postfiatd permalinks use
`https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/<path>#L<start>-L<end>`.
Pack files are cited by relative path; their digests are in
`SHA256SUMS` and `manifest.json` (`primary_digest` there is the
single digest to quote for the pack contents).

Labels: **OBSERVED** = read/counted in the pinned source;
**SIMULATED** = deterministic harness output; **UNSUPPORTED** = not
established by this pack — do not cite as fact.

| # | Claim | Label | Script | Raw output (SHA-256) | Primary source |
|---|---|---|---|---|---|
| 1 | Post-fix threshold is 67/100 with strict `>`; denominator is trusted validations received | OBSERVED | `scripts/pinned_inventory.py` | `outputs/pinned-inventory.json` (`4f36795b26696531ad6da93f9abdd82e4df9e3c0d0fbc5054f542404a23418c0`) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/SystemParameters.h#L83-L88 ; https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L325-L377 |
| 2 | 23/35 support enables on day 15.0163 when 8 non-supporters are offline and quorum holds | SIMULATED | `scripts/simulator.py` | `outputs/S1-quorum-minority-enablement.json` (`01c39b7ace6501dc528c7de4fee0022964fefab82f6448a5268f77b3e26bd027`) | claim 1; quorum https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/ValidatorList.cpp#L1898-L1934 |
| 3 | Baseline 30/35 enables day 14.0089, 0 missed | SIMULATED | `scripts/simulator.py` | `outputs/S0-baseline.json` (`14dfb4c5501b2da844ce4078fbcff65d37fdc629e775333da3c569d065b63670`) | hold https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/SystemParameters.h#L87-L88 |
| 4 | 12 vetoes stall a 30/35 amendment for 21 days; one un-veto insufficient | SIMULATED | `scripts/simulator.py` | `outputs/S2-veto-deadlock.json` (`04d211d77b4e980f4c5fbe0a305df7b2888d6082229102b5e75448e22612facc`) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L735-L759 |
| 5 | Majority loss after 12.0059 days restarts the hold; enablement day 26.1096 | SIMULATED | `scripts/simulator.py` | `outputs/S3-majority-loss-clock-restart.json` (`e5b223787349d3381576442c39ac627f0c74f6914f22ce0f8f17ab8954973252`) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L884-L924 |
| 6 | Manifest rotation recovers signing key; revocation removes validator, quorum 24 to 23 | SIMULATED | `scripts/simulator.py` | `outputs/S4-compromised-validator-key.json` (`5281beb924cc185758e8cf44af188a68de42624d9c456f4e9095f28065311eb8`) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/Manifest.h#L66-L77 |
| 7 | Fees are deducted, destroyed, ledger total decremented; no validator reward | OBSERVED | `scripts/pinned_checks.py` | `outputs/pinned-checks.log` (`647d642ace16d7163a8163b5bdc7c3af08493acf34a434c38396b25a5c2e1d77`) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/Transactor.cpp#L1415-L1420 ; https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/ledger/Ledger.h#L232-L236 |
| 8 | No treasury mechanism in `src/`, `include/`, `docs/` (0 hits) | OBSERVED | `scripts/pinned_checks.py` | `outputs/pinned-checks.log` (digest as claim 7) | exhaustive term search; scope and counts in the log |
| 9 | Enabled amendment cannot be disabled; binary rollback is a different mechanism | OBSERVED | `scripts/pinned_checks.py` | `outputs/pinned-checks.log` (digest as claim 7) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/AmendmentTable.cpp#L297-L302 ; https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/docs/RELEASE.md#L79-L87 |
| 10 | Fee vote moves only on a modal majority; silent validators count as no-vote | OBSERVED (PARTIAL coverage) | `scripts/pinned_inventory.py` | `outputs/pinned-inventory.json` (digest as claim 1) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/FeeVoteImpl.cpp#L69-L86 |
| 11 | Majority-time override floor is 15 minutes, per server | OBSERVED | `scripts/pinned_inventory.py` | `outputs/pinned-inventory.json` (digest as claim 1) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/core/detail/Config.cpp#L895-L899 |
| 12 | 19 controls with statuses and measurements | SIMULATED + OBSERVED | `scripts/build_controls.py` | `outputs/controls.json` (`08b4f7234488b80867af714c398a7eff0915f1b22fc62e790ef7bb24463fd4a0`) | `docs/control-inventory.md` |
| 13 | Scenario severities 1 HIGH / 2 MEDIUM / 1 LOW / 1 INFO, each row with `output_path` | SIMULATED | `scripts/simulator.py` | `outputs/matrix.json` (`294213b52314979daf8138b76539d1b2b4d5282953409f0cec3368d7fb33a174`) | `docs/findings-report.md` |
| 14 | Pack reproduces from a fresh copy; digests verify | OBSERVED | `scripts/make_transcript.py`, `scripts/verify_digests.py` | `outputs/fresh-clone-reproduction.log` | `manifest.json` primary_digest recorded in the transcript |
| 15 | The post-fix 67% threshold amendment has activated on a live network | UNSUPPORTED | — | — | needs a live ledger Amendments-object check; not done |
| 16 | A live network's UNL size, quorum percentage (67% vs 80%), or validator attendance | UNSUPPORTED | — | — | model parameters only; no live network observed |
| 17 | Runtime fee accounting, TrustedVotes expiry, and publisher-failure behaviour under load | UNSUPPORTED | — | — | no node was run |
| 18 | Treasury or rollback mechanisms outside the searched trees / pinned commit (off-protocol, other branches, deployed binaries) | UNSUPPORTED | — | — | absence is bounded to `src/`, `include/`, `docs/` at the pinned commit |
| 19 | Majority can advance while the chain is halted below quorum | UNSUPPORTED | — | — | deliberately not claimed; S1 keeps quorum satisfied |
| 20 | Operator runbooks exist (or do not) outside the assessed repository | UNSUPPORTED | — | — | only `docs/` at the pinned commit was assessed |
