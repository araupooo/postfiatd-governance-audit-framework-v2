# Findings report

Pinned postfiatd commit: `0085a1ff885d6a446369cf73a4430f75af22be55`. Scenario severities are in
`outputs/matrix.json` (1 HIGH, 2 MEDIUM, 1 LOW, 1 INFO; every row
carries `output_path`). Source-level findings F5-F7 are ranked on the
same scale but are not scenario rows. Labels: SIMULATED = harness
output; OBSERVED = pinned source; UNSUPPORTED = not established.

## HIGH

### F1 — A minority of the UNL can enable an amendment while quorum is maintained (S1, SIMULATED)

23/35 support (65.7% of the UNL) does not pass at full attendance
(threshold 23, strict `>`: `AmendmentTable.cpp:359-377`). With 8
non-supporters offline, trusted validations fall to 27, the threshold
falls to 18, quorum (24) is still met with margin 3, majority is
gained on day 1.0074 and the amendment enables on day 15.0163 with
0 ledgers missed (`outputs/S1-quorum-minority-enablement.json`).
The denominator is validations received, not UNL size
(`AmendmentTable.cpp:344-356`). Mitigation is operational: restore
validators before the hold completes and alarm on majority gains
during partial outages; no code gate freezes amendment voting while
attendance is reduced but quorum holds. Whether this has occurred on
a live network is UNSUPPORTED.

### F5 — An enabled amendment cannot be rolled back (C18, OBSERVED)

One-way switch (`AmendmentTable.cpp:297-302`); `enable()` only sets
`s.enabled = true` (`:761-770`); 0 disable-path hits in production
source (`outputs/pinned-checks.log`). A faulty activation can only
be fixed forward: a superseding amendment (another 14-day hold) or a
binary rollout with amendment-blocked enforcement. Binary/image
rollback (`docs/RELEASE.md:79-87`) reverts software, not the enabled
amendment set, and test-only `disableFeature` helpers are not a
production path.

## MEDIUM

### F2 — 12 vetoes stall an amendment indefinitely (S2, SIMULATED)

Support 30 to 18 on day 3.0104, majority lost after holding 3.0104
days; one un-veto on day 10.003 raises support to 19, still below
the bar; never enabled in 21 days
(`outputs/S2-veto-deadlock.json`). Vetoes persist until explicitly
un-vetoed (`AmendmentTable.cpp:735-759`) with no expiry or override:
12 of 35 validators (34.3%) can block any amendment, including a
critical fix. Treat a veto count near the blocking threshold as a
governance incident.

### F3 — A short support dip forfeits all banked majority time (S3, SIMULATED)

Majority held 12.0059 days, dipped to 22/35 for one flag interval,
and the 14-day clock restarted from zero; enablement moved from day
14.0089 (S0 baseline) to day 26.1096
(`outputs/S3-majority-loss-clock-restart.json`). No grace period, no
partial credit (`AmendmentTable.cpp:884-924`). Keep support well
above the bar until enablement; expect the date to slip on any dip.

### F6 — No treasury control exists; fee votes are the only economic control (C15/C13, OBSERVED)

0 treasury hits in `src/`, `include/`, `docs/`
(`outputs/pinned-checks.log`). The fee vote moves only on a modal
majority within [current, target] and silent validators count as
no-votes (`FeeVoteImpl.cpp:69-86,195-243`), so a split field cannot
move even if most voters want some change (PARTIAL coverage: read
from source, not re-simulated). Any future treasury is a new
governance surface with no precedent in the assessed code.

### F7 — The 14-day hold is a local default, not a network invariant (C01, OBSERVED)

`AMENDMENT_MAJORITY_TIME` defaults to 2 weeks
(`SystemParameters.h:88`, `Config.h:247-248`) but is
operator-configurable down to a 15-minute floor
(`Config.cpp:895-899`), per server, with no network-wide check that
it was shortened. A coordinated shortening, or a widely copied
config, collapses the review window. Treat the hold as an agreed
governance parameter and monitor it. The 15-minute configuration was
not simulated in this pack.

## LOW

### F4 — Key compromise is recoverable, manually; revocation is permanent (S4, SIMULATED)

One manifest rotation (sequence 1 to 2) recovers a signing key with
0 missed ledgers; one revocation manifest (0xFFFFFFFF) removes a
master-key-compromised validator (UNL 35 to 34, quorum 24 to 23) and
the amendment still enables on day 14.0089
(`outputs/S4-compromised-validator-key.json`; mechanism
`Manifest.h:66-77`). No automation rotates a compromised key, and a
revoked master key can never return. Operators need a tested runbook
and a pre-staged replacement validator.

### F8 — Fee burn is clean; there is no validator subsidy to govern (C14, OBSERVED)

Deduction `Transactor.cpp:445`, destruction
`Transactor.cpp:1415-1420` via `ApplyContext.h:128-132`, ledger
total decremented `Ledger.h:232-236`; 0 validator-reward /
block-reward / coinbase hits in `src/` + `include/`
(`outputs/pinned-checks.log`). PASS at source level; no live
transaction was run, so runtime fee accounting is UNSUPPORTED here.

## INFO

### F9 — Baseline stack works under normal conditions (S0, SIMULATED)

30/35 support, threshold 23, majority day 0, enabled day 14.0089,
quorum 24, 0 ledgers missed (`outputs/S0-baseline.json`). Every
finding above is about a condition breaking: attendance, vetoes,
dips, key compromise, or absent mechanisms.
