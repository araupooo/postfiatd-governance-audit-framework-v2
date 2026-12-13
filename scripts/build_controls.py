#!/usr/bin/env python3
"""Build outputs/controls.json from scenario outputs + pinned checks."""
import csv, io, json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "outputs"
def load(name): return json.loads((out / name).read_text())
s0, s1, s2, s3, s4 = (load(f"S{i}-{n}.json") for i, n in [
    (0, "baseline"), (1, "quorum-minority-enablement"), (2, "veto-deadlock"),
    (3, "majority-loss-clock-restart"), (4, "compromised-validator-key")])
pc = load("pinned-checks.json")
controls = [
 dict(id="C00", domain="amendment", name="post-fix 67% amendment threshold, strict >",
      status="MEASURED", label="SIMULATED",
      source="include/xrpl/protocol/SystemParameters.h:83-88; src/xrpld/app/misc/detail/AmendmentTable.cpp:325-341,359-377",
      measurement=f"S0 threshold {s0['final_threshold']} at 35 validations, 30 support passes; S1 23 support does not pass at 35 validations but passes at 27 (threshold 18) and enables day {s1['enabled_day']}."),
 dict(id="C01", domain="amendment", name="14-day majority hold, restart on majority loss",
      status="MEASURED", label="SIMULATED",
      source="include/xrpl/protocol/SystemParameters.h:88; src/xrpld/core/Config.h:247-248; src/xrpld/app/misc/detail/AmendmentTable.cpp:884-924",
      measurement=f"S0 enabled day {s0['enabled_day']}; S3 held {s3['held_days_at_each_loss']} days then lost majority, enabled day {s3['enabled_day']} (banked days forfeited). Operator override floor 15 minutes: src/xrpld/core/detail/Config.cpp:895-899 (OBSERVED, not simulated)."),
 dict(id="C02", domain="amendment", name="flag-ledger voting cadence (256 ledgers)",
      status="MEASURED", label="SIMULATED", source="src/xrpld/app/ledger/Ledger.h:426-429",
      measurement=f"S0 evaluated {s0['flag_ledgers']} flag ledgers over {s0['duration_days']} virtual days."),
 dict(id="C03", domain="amendment", name="veto / un-veto persistence",
      status="MEASURED", label="SIMULATED",
      source="src/xrpld/app/misc/detail/AmendmentTable.cpp:600-624,735-759",
      measurement=f"S2 {s2['vetoes']} vetoes, {s2['unvetoes']} un-veto, enabled={s2['enabled']} over {s2['duration_days']} days."),
 dict(id="C04", domain="amendment", name="unknown amendment effectively vetoed",
      status="OBSERVED", label="OBSERVED",
      source="src/xrpld/app/misc/detail/AmendmentTable.cpp:646-649",
      measurement="Source comment and down-vote handling read at the pinned commit; not separately simulated."),
 dict(id="C05", domain="amendment", name="DefaultYes / DefaultNo vote behaviour",
      status="OBSERVED", label="OBSERVED", source="docs/AmendmentDevelopment.md:75-91",
      measurement="DefaultYes auto-votes (67% activation); DefaultNo requires explicit configuration. Read at the pinned commit; not separately simulated."),
 dict(id="C06", domain="validator", name="67% validation quorum with 60% absolute floor",
      status="MEASURED", label="SIMULATED",
      source="src/xrpld/app/misc/detail/ValidatorList.cpp:1898-1934",
      measurement=f"Quorum {s0['final_quorum']} at UNL 35; S1 min quorum margin {s1['min_quorum_margin']} (27 online), {s1['ledgers_missed']} ledgers missed; S4 quorum {s4['final_quorum']} at UNL 34."),
 dict(id="C07", domain="validator", name="quorum disabled when too many publishers unavailable",
      status="OBSERVED", label="OBSERVED",
      source="src/xrpld/app/misc/detail/ValidatorList.cpp:1859-1896",
      measurement="calculateQuorum returns size_t max when unavailable publishers reach the error threshold. Read at the pinned commit; publisher churn not simulated in this pack."),
 dict(id="C08", domain="validator", name="publisher listThreshold (1 if <3 publishers, else N/2+1)",
      status="OBSERVED", label="OBSERVED",
      source="src/xrpld/app/misc/detail/ValidatorList.cpp:197-215",
      measurement="Threshold computation read at the pinned commit; not separately simulated."),
 dict(id="C09", domain="validator", name="manifest rotation by higher sequence",
      status="MEASURED", label="SIMULATED", source="src/xrpld/app/misc/Manifest.h:66-77",
      measurement=f"S4 {s4['manifest_rotations']} rotation (sequence 1 to 2), {s4['ledgers_missed']} ledgers missed."),
 dict(id="C10", domain="validator", name="master-key revocation (sequence 0xFFFFFFFF)",
      status="MEASURED", label="SIMULATED", source="src/xrpld/app/misc/Manifest.h:70-77,133-141",
      measurement=f"S4 {s4['manifest_revocations']} revocation; UNL 35 to {s4['final_unl']}, quorum 24 to {s4['final_quorum']}."),
 dict(id="C11", domain="validator", name="negative UNL watermarks and 25% cap",
      status="OBSERVED", label="OBSERVED", source="src/xrpld/app/misc/NegativeUNLVote.h:50-78",
      measurement="Low/high watermarks 50%/80% of a flag period, max 25% of UNL listed. Read at the pinned commit; not separately simulated."),
 dict(id="C12", domain="validator", name="validator exclusion (67% agreement, one change per 10 ledgers)",
      status="OBSERVED", label="OBSERVED", source="docs/Exclusions.md:5,41",
      measurement="Agreement threshold and gradual application read at the pinned commit; not separately simulated."),
 dict(id="C13", domain="fee-treasury", name="fee vote: trusted-only, most-voted value in [current,target]",
      status="PARTIAL", label="OBSERVED",
      source="src/xrpld/app/misc/FeeVoteImpl.cpp:69-86,195-243",
      measurement="Modal-value rule and trusted-only ballots read at the pinned commit. Split-ballot behaviour is not re-simulated in this pack, so coverage is partial."),
 dict(id="C14", domain="fee-treasury", name="fee burn, no validator subsidy",
      status=pc["C14_fee_burn"], label="OBSERVED",
      source="src/xrpld/app/tx/detail/Transactor.cpp:445,1415-1420; src/xrpld/app/tx/detail/ApplyContext.h:128-132; src/xrpld/app/ledger/Ledger.h:232-236",
      measurement=f"Destruction chain asserted by scripts/pinned_checks.py; validator-reward hits={pc['counts']['validator_reward_hits']}. Source-level only; no live transaction was run."),
 dict(id="C15", domain="fee-treasury", name="treasury control",
      status=pc["C15_treasury"], label="OBSERVED", source="absence: 0 hits in src/, include/, docs/",
      measurement=f"treasury term hits={pc['counts']['treasury_hits']} over the searched trees (outputs/pinned-checks.log). Absence is bounded to those trees."),
 dict(id="C16", domain="upgrade-rollback", name="sequential validator rollout (max-parallel 1)",
      status="OBSERVED", label="OBSERVED", source="docs/DeploymentWorkflows.md:85",
      measurement="Validators deploy sequentially to maintain quorum during rolling restarts. Read at the pinned commit."),
 dict(id="C17", domain="upgrade-rollback", name="amendment-blocked enforcement for unsupported amendments",
      status="OBSERVED", label="OBSERVED", source="src/xrpld/app/tx/detail/Change.cpp:355-371",
      measurement="Unsupported enabled amendment sets amendment-blocked state. Read at the pinned commit; blocked-validator dynamics not simulated in this pack."),
 dict(id="C18", domain="upgrade-rollback", name="amendment rollback",
      status=pc["C18_amendment_rollback"], label="OBSERVED",
      source="src/xrpld/app/misc/detail/AmendmentTable.cpp:297-302,761-770; docs/RELEASE.md:79-87 (binary rollback only)",
      measurement=f"Disable-path hits in production source={pc['counts']['disable_path_hits']}; one-way switch comment present. Binary/image rollback exists and is not amendment rollback."),
]
(out / "controls.json").write_text(json.dumps(controls, indent=2, sort_keys=True) + "\n")
buf = io.StringIO(); wr = csv.DictWriter(buf, fieldnames=list(controls[0]), lineterminator="\n")
wr.writeheader(); wr.writerows(controls)
(out / "controls.csv").write_text(buf.getvalue())
print(f"controls: {len(controls)} rows")
