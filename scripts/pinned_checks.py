#!/usr/bin/env python3
"""Source-level checks for fee burn, treasury absence, rollback absence.

Stdlib only. Exit 2 = UNTESTABLE (pinned source absent); the script never
passes vacuously. Search scopes are stated in the output so absence claims
are bounded to exactly the trees searched.
"""
import argparse, hashlib, json, pathlib, re, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

def search(src, subdirs, pattern, exclude_tests=False):
    rx = re.compile(pattern, re.I); hits = []; scanned = 0
    for sub in subdirs:
        base = src / sub
        if not base.is_dir(): continue
        for p in sorted(base.rglob("*")):
            if not p.is_file(): continue
            rel = p.relative_to(src).as_posix()
            if exclude_tests and (rel.startswith("src/test/") or "/test/" in rel): continue
            scanned += 1
            try: text = p.read_text("utf-8", "replace")
            except OSError: continue
            for i, line in enumerate(text.splitlines(), 1):
                if rx.search(line): hits.append(f"{rel}:{i}")
    return hits, scanned

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True)
    ap.add_argument("--out-dir")
    args = ap.parse_args(); src = pathlib.Path(args.src)
    if not (src / "src/xrpld/app/tx/detail/Transactor.cpp").is_file():
        print("UNTESTABLE: pinned source not found at --src"); return 2
    lines = []
    def emit(s=""): lines.append(s); print(s)
    emit(f"pinned_commit={PIN}")
    # C14 fee burn chain
    chain = [("src/xrpld/app/tx/detail/Transactor.cpp", 445, "Transactor::payFee"),
             ("src/xrpld/app/tx/detail/Transactor.cpp", 1420, "ctx_.destroyXRP(fee)"),
             ("src/xrpld/app/tx/detail/ApplyContext.h", 131, "view_->rawDestroyXRP(fee)"),
             ("src/xrpld/app/ledger/Ledger.h", 235, "info_.drops -= fee")]
    c14_ok = True
    for rel, ln, needle in chain:
        text = (src / rel).read_text("utf-8", "replace").splitlines()
        found = ln <= len(text) and needle in text[ln-1]
        c14_ok &= found
        emit(f"C14 {rel}:{ln} needle={needle!r} found={found}")
    reward_hits, n1 = search(src, ["src", "include"],
                              r"validatorReward|blockReward|coinbase|validator_reward")
    emit(f"C14 validator-reward/block-reward/coinbase hits={len(reward_hits)} files_scanned={n1}")
    c14 = "PASS" if c14_ok and not reward_hits else "FAIL"
    emit(f"C14 fee burn verdict={c14}")
    # C15 treasury absence
    treasury_hits, n2 = search(src, ["src", "include", "docs"],
                                r"treasury|sfTreasury|treasuryAccount")
    emit(f"C15 treasury/sfTreasury/treasuryAccount hits={len(treasury_hits)} files_scanned={n2} scope=src,include,docs")
    c15 = "MEASURED-ABSENT" if not treasury_hits else "PRESENT"
    emit(f"C15 treasury verdict={c15}")
    # C18 rollback absence in production source
    rb_hits, n3 = search(src, ["src", "include"],
                         r"s\.enabled\s*=\s*false|unEnable|disableFeature|rollbackAmendment",
                         exclude_tests=True)
    emit(f"C18 disable-path hits={len(rb_hits)} files_scanned={n3} scope=src,include excluding tests")
    for h in rb_hits: emit(f"C18 hit {h}")
    amend = (src / "src/xrpld/app/misc/detail/AmendmentTable.cpp").read_text("utf-8", "replace")
    oneway = "one-way switch" in amend
    emit(f"C18 one-way-switch comment present={oneway} (AmendmentTable.cpp:297-302)")
    c18 = "MEASURED-ABSENT" if not rb_hits and oneway else "PRESENT"
    emit(f"C18 amendment rollback verdict={c18}")
    emit("C18 note: binary/image rollback (docs/RELEASE.md:79-87) and test-only "
         "disableFeature helpers are not amendment rollback")
    result = {"pinned_commit": PIN, "label": "OBSERVED",
              "C14_fee_burn": c14, "C15_treasury": c15, "C18_amendment_rollback": c18,
              "files_scanned": n2,
              "counts": {"validator_reward_hits": len(reward_hits),
                         "treasury_hits": len(treasury_hits),
                         "disable_path_hits": len(rb_hits)}}
    emit("result_json=" + json.dumps(result, sort_keys=True))
    if args.out_dir:
        out = pathlib.Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
        (out / "pinned-checks.log").write_text("\n".join(lines) + "\n")
        (out / "pinned-checks.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        emit(f"pinned-checks.log sha256={hashlib.sha256((out/'pinned-checks.log').read_bytes()).hexdigest()}")
    return 0 if c14 == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
