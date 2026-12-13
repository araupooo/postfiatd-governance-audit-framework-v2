# postfiatd Governance-Audit Framework v2

Governance audit of postfiatd at pinned commit
`0085a1ff885d6a446369cf73a4430f75af22be55` (2026-10-10), covering four domains:
amendment quorum and veto, validator-set governance and key
compromise, fee and treasury controls, and upgrade and rollback
procedures. Every cited line number was read on a local checkout of
the pinned commit and is machine-checked by
`scripts/pinned_inventory.py` (32 citations, excerpt and file
digests in `outputs/pinned-inventory.json`).

## Reproduce

```bash
bash scripts/run_all.sh
```

Exit 0 expected: scenario outputs and controls regenerated
byte-for-byte, all digests verified. The committed fresh-copy
transcript is `outputs/fresh-clone-reproduction.log`.

With a postfiatd checkout at the pinned commit, the full check
(digests, pinned-inventory diff excluding the volatile
`files_scanned` count, pinned source checks, scenario rerun diff):

```bash
python3 scripts/ci_check.py --pinned-src <postfiatd-checkout>
```

CI (`.github/workflows/ci.yml`) runs exactly that, checking out the
pinned commit first. All scripts are Python standard library only.

## Headline results

Labels: **OBSERVED** = read from the pinned source or counted by a
search over it; **SIMULATED** = produced by the deterministic harness
in `scripts/simulator.py`; **UNSUPPORTED** = not established by this
pack (see `docs/claim-evidence-index.md`). No live node or live
network was observed.

- **HIGH (SIMULATED, S1):** 23/35 support (65.7% of the UNL) cannot
  pass at full attendance, but with 8 non-supporters offline the
  threshold denominator falls to 27 trusted validations (threshold
  18) while quorum (24) is still met; the minority gains majority on
  day 1.0074 and the amendment enables on day 15.0163.
- **HIGH (OBSERVED, C18):** an enabled amendment cannot be rolled
  back — one-way switch, no disable path in production source.
  Binary/image rollback exists and is not amendment rollback.
- **MEDIUM (SIMULATED, S2):** 12 vetoes stall a 30/35 amendment
  indefinitely; one un-veto leaves support at 19, below the bar.
- **MEDIUM (SIMULATED, S3):** a support dip after 12.0059 banked
  days restarts the 14-day clock; enablement slips from day 14.0089
  (baseline S0) to day 26.1096.
- **MEDIUM (OBSERVED, C15):** no treasury mechanism exists in
  `src/`, `include/`, or `docs/` (0 hits); fee votes are the only
  economic control, and they move only on a modal majority (C13,
  PARTIAL coverage).
- **LOW (SIMULATED, S4):** signing-key compromise recovers by
  manifest rotation with no missed ledgers; master-key revocation
  removes the validator (UNL 35 to 34, quorum 24 to 23) and is
  irreversible.
- **PASS (OBSERVED, C14):** fees are deducted, destroyed, and the
  ledger total is decremented; no validator-reward path exists.

Controls: 19 total — see `outputs/controls.json` and
`docs/control-inventory.md`. Scenarios: 5 (S0-S4), severity
1 HIGH, 2 MEDIUM, 1 LOW, 1 INFO in `outputs/matrix.json`; every
matrix row carries `output_path` to its raw output. Source-level
findings (C14/C15/C18) are ranked separately in
`docs/findings-report.md`.

## Layout

- `scenarios/` — 5 deterministic scenario definitions (JSON).
- `scripts/` — simulator, controls builder, pinned inventory and
  source checks, manifest/digest tooling, CI check, transcript maker.
- `outputs/` — unedited harness outputs (JSON + CSV per scenario),
  `matrix.json`/`matrix.csv`, `controls.json`/`controls.csv`,
  `pinned-inventory.json`, `pinned-checks.json`/`pinned-checks.log`,
  `fresh-clone-reproduction.log`.
- `docs/` — control inventory, findings, methodology, integration
  decision record, claim-evidence index.
- `manifest.json` — per-file SHA-256 plus `primary_digest` (SHA-256
  of the sorted digest lines). `SHA256SUMS` covers every file except
  itself and `outputs/run_all.log`.

## Limitations

- Vote-math model, not a node: trusted validations received are
  modelled as the online trusted count; TrustedVotes expiry,
  consensus timing, and transaction flow are not modelled. One
  ledger close is 4 s of virtual time; flag steps are 1024 s.
- Whether the post-fix 67% threshold amendment has activated on any
  live network is UNSUPPORTED by this pack; it needs a live ledger
  Amendments-object check.
- Absence claims (treasury, rollback) are bounded to the searched
  trees at the pinned commit.
