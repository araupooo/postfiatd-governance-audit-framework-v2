# Control inventory

Pinned postfiatd commit: `0085a1ff885d6a446369cf73a4430f75af22be55`. Every file:line below was read on a
local checkout of that commit and is asserted by
`scripts/pinned_inventory.py`; excerpt SHA-256, file SHA-256, and git
blob SHA-1 for each citation are in `outputs/pinned-inventory.json`
(32 citations). Status: MEASURED = exercised by the harness;
PARTIAL = source-read with a stated coverage gap; OBSERVED = read at
the pinned commit, not simulated; MEASURED-ABSENT = absence counted
by search; PASS = source chain asserted. Full measurements:
`outputs/controls.json` / `outputs/controls.csv` (19 controls).

## Domain 1 — Amendment quorum and veto

| ID | Control | Source (pinned) | Evidence | Status |
|---|---|---|---|---|
| C00 | Post-fix 67% threshold (67/100), strict `>`; pre-fix 204/256 with `>=`; one-validator `>=` exception | `include/xrpl/protocol/SystemParameters.h:83-88`; `src/xrpld/app/misc/detail/AmendmentTable.cpp:325-341,359-377` | S0, S1 | MEASURED |
| C01 | 14-day majority hold; loss restarts the clock; operator override floor 15 minutes | `SystemParameters.h:88`; `src/xrpld/core/Config.h:247-248`; `src/xrpld/core/detail/Config.cpp:895-899`; `AmendmentTable.cpp:884-924` | S0, S3 | MEASURED |
| C02 | Flag-ledger voting cadence, every 256 ledgers | `src/xrpld/app/ledger/Ledger.h:426-429` | S0 | MEASURED |
| C03 | Veto/un-veto by config and persisted vote; no expiry | `AmendmentTable.cpp:600-624,735-759` | S2 | MEASURED |
| C04 | Unknown amendment effectively vetoed | `AmendmentTable.cpp:646-649` | source | OBSERVED |
| C05 | DefaultYes auto-votes; DefaultNo needs explicit configuration | `docs/AmendmentDevelopment.md:75-91` | source | OBSERVED |

Threshold denominator note: `AmendmentSet` computes the threshold
from trusted validations received (`AmendmentTable.cpp:344-356`),
not from UNL size. That is the mechanism behind finding F1.

## Domain 2 — Validator-set governance and key compromise

| ID | Control | Source (pinned) | Evidence | Status |
|---|---|---|---|---|
| C06 | 67% validation quorum, 60% absolute floor of original UNL | `src/xrpld/app/misc/detail/ValidatorList.cpp:1898-1934` | S0, S1, S4 | MEASURED |
| C07 | Quorum disabled when unavailable publishers reach the error threshold | `ValidatorList.cpp:1859-1896` | source | OBSERVED |
| C08 | Publisher listThreshold: 1 if <3 publishers, else N/2+1 | `ValidatorList.cpp:197-215` | source | OBSERVED |
| C09 | Manifest rotation: higher sequence supersedes ephemeral key | `src/xrpld/app/misc/Manifest.h:66-77` | S4 | MEASURED |
| C10 | Master-key revocation at sequence 0xFFFFFFFF, irreversible | `Manifest.h:70-77,133-141` | S4 | MEASURED |
| C11 | Negative UNL: 50%/80% watermarks, 25% of UNL max listed | `src/xrpld/app/misc/NegativeUNLVote.h:50-78` | source | OBSERVED |
| C12 | Validator exclusion: 67% agreement, one change per 10 ledgers | `docs/Exclusions.md:5,41` | source | OBSERVED |

The quorum comment at `ValidatorList.cpp:1898-1900` states the 67%
quorum is for devnet/testnet and should revert to 80% for mainnet;
whether any live network uses 67% or 80% is UNSUPPORTED here.

## Domain 3 — Fee and treasury controls

| ID | Control | Source (pinned) | Evidence | Status |
|---|---|---|---|---|
| C13 | Fee vote: trusted-only ballots on flag ledgers, most-voted value within [current, target], silent validators count as no-vote | `src/xrpld/app/misc/FeeVoteImpl.cpp:69-86,195-243` | source | PARTIAL |
| C14 | Fee burn: deducted in `payFee`, destroyed via `destroyXRP`, ledger total decremented; no validator reward | `src/xrpld/app/tx/detail/Transactor.cpp:445,1415-1420`; `src/xrpld/app/tx/detail/ApplyContext.h:128-132`; `src/xrpld/app/ledger/Ledger.h:232-236` | `outputs/pinned-checks.log` | PASS |
| C15 | Treasury control | absent: 0 hits for treasury/sfTreasury/treasuryAccount in `src/`, `include/`, `docs/` | `outputs/pinned-checks.log` | MEASURED-ABSENT |

C13 is PARTIAL because split-ballot dynamics are read from source,
not re-simulated in this pack. C14 is source-level only; no live
transaction was run.

## Domain 4 — Upgrade and rollback procedures

| ID | Control | Source (pinned) | Evidence | Status |
|---|---|---|---|---|
| C16 | Sequential validator rollout (`max-parallel: 1`) to maintain quorum | `docs/DeploymentWorkflows.md:85` | source | OBSERVED |
| C17 | Amendment-blocked state when an unsupported amendment enables | `src/xrpld/app/tx/detail/Change.cpp:355-371` | source | OBSERVED |
| C18 | Amendment rollback | absent: one-way switch `AmendmentTable.cpp:297-302`, enable only sets `s.enabled = true` (`:761-770`), 0 disable-path hits in production source; binary rollback `docs/RELEASE.md:79-87` is a different mechanism | `outputs/pinned-checks.log` | MEASURED-ABSENT |

Emergency-upgrade consequence: a critical fix either waits out the
14-day amendment hold (C01) or ships as a binary rollout (C16) with
amendment-blocked enforcement (C17) for slow upgraders. There is no
undo for an enabled amendment (C18); safety must be pre-activation.
