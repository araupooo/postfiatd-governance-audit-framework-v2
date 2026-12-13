# Integration decision record

Pinned postfiatd commit: `0085a1ff885d6a446369cf73a4430f75af22be55`. Decisions for anyone integrating
against, operating, or building governance tooling on this code.
Each decision states its evidence label; UNSUPPORTED items must not
be relied on until independently established.

## Decisions

- **D1 — Treat amendment enablement as irreversible.** Evidence:
  OBSERVED, C18 (one-way switch, no disable path). Integration
  consequence: pre-activation gates (veto review, DefaultNo for
  non-critical amendments, support monitoring during the 14-day
  hold) are the only brakes. Emergency response plans must be
  fix-forward (superseding amendment) or binary rollout; do not
  write a rollback runbook for enabled amendments.
- **D2 — Alarm on majority gains during reduced attendance.**
  Evidence: SIMULATED, S1/F1 (minority of the UNL enables while
  quorum holds). Monitoring must track trusted-validations
  denominator and support fraction of the full UNL, not only
  pass/fail against the current threshold. Restore offline
  validators well inside the 14-day hold.
- **D3 — Treat veto count as a governance health metric.**
  Evidence: SIMULATED, S2/F2; OBSERVED persistence, C03. A blocking
  minority (12 of 35 in the model) has no expiry; escalation is
  persuasion or the binary-rollout path, so detect approach to the
  blocking threshold early.
- **D4 — Plan activation dates with dip risk.** Evidence:
  SIMULATED, S3/F3. Any majority loss restarts the full hold; keep
  support margin above the threshold and communicate enablement
  dates as conditional.
- **D5 — Do not assume a treasury or validator subsidy exists.**
  Evidence: OBSERVED, C15 MEASURED-ABSENT and C14 PASS (fees burn).
  Economic integration must use fee votes (modal majority, C13) or
  off-protocol arrangements; a future on-protocol treasury needs
  its own audit before reliance.
- **D6 — Pre-stage key-compromise response.** Evidence: SIMULATED,
  S4/F4; OBSERVED mechanism, C09/C10. Rotation is manual and
  revocation is permanent: keep master keys offline, test manifest
  rotation, and pre-stage a replacement validator identity.
- **D7 — Pin and monitor the majority-time configuration.**
  Evidence: OBSERVED, C01/F7 (15-minute floor, per-server). Agree
  the hold network-wide, include it in config review, and alert on
  divergence between validators.
- **D8 — Sequential rollout is the upgrade path.** Evidence:
  OBSERVED, C16/C17. Roll validators one at a time to preserve
  quorum; expect slow upgraders to become amendment-blocked and
  prune persistently blocked validators from publisher lists.

## Assumptions and unsupported items

- The assessed source is the pinned commit; deployed binaries from
  other commits, and any live network's UNL size, quorum setting
  (67% vs 80%), or amendment activation state, are UNSUPPORTED by
  this pack and must be checked live before operational use.
- Scenario validator counts (UNL 35) and event timings are model
  parameters, not measurements of a live validator set.
- Runtime behaviour (fee accounting under load, TrustedVotes
  expiry, publisher failure modes) is UNSUPPORTED here; source
  reading and vote-math simulation do not establish it.
