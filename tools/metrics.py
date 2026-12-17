#!/usr/bin/env python3
"""Collect a reproducible quality-metrics snapshot for the Zinnia code base.

Usage:  python tools/metrics.py <repo_dir> <out_json>

Requires radon, flake8, pylint and bandit on PATH (all in requirements/dev.txt).
Tests and migrations are excluded. The same settings are used for the baseline and the modernized version, so the
numbers are directly comparable.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

SRC = "zinnia"
EXCLUDE = "zinnia/tests/*,zinnia/migrations/*"


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def radon_metrics(repo):
    cc = json.loads(run(["radon", "cc", "-j", "-e", EXCLUDE, SRC], repo).stdout)
    blocks = [b for f in cc.values() if isinstance(f, list) for b in f]
    comp = [b["complexity"] for b in blocks]
    mi = json.loads(run(["radon", "mi", "-j", "-e", EXCLUDE, SRC], repo).stdout)
    mis = [v["mi"] for v in mi.values() if isinstance(v, dict) and "mi" in v]
    raw = json.loads(run(["radon", "raw", "-j", "-e", EXCLUDE, SRC], repo).stdout)
    sloc = sum(v["sloc"] for v in raw.values() if isinstance(v, dict))
    worst = sorted(blocks, key=lambda b: -b["complexity"])[:5]
    return {
        "sloc": sloc,
        "functions": len(comp),
        "cc_avg": round(sum(comp) / len(comp), 2) if comp else 0,
        "cc_max": max(comp) if comp else 0,
        "cc_ge_6": sum(c >= 6 for c in comp),
        "mi_avg": round(sum(mis) / len(mis), 1) if mis else 0,
        "mi_min": round(min(mis), 1) if mis else 0,
        "worst_blocks": [f'{b["name"]} ({b["complexity"]})' for b in worst],
    }


def flake8_metrics(repo):
    out = run(["flake8", "--max-line-length=120", "--exit-zero",
               "--format=%(code)s", "--exclude=zinnia/tests,zinnia/migrations", SRC], repo).stdout.split()
    by = {}
    for code in out:
        by[code] = by.get(code, 0) + 1
    return {"flake8_total": len(out), "flake8_by_code": dict(sorted(by.items()))}


def pylint_metrics(repo):
    # import-error is disabled so the tool environment does not need the app's
    # dependencies; everything else uses pylint defaults.
    res = run(["pylint", SRC, "--disable=import-error", "--min-similarity-lines=4", "--ignore=tests,migrations",
               "--output-format=json2", "--exit-zero"], repo)
    data = json.loads(res.stdout)
    msgs = data["messages"]
    cat = {}
    sym = {}
    for m in msgs:
        cat[m["type"]] = cat.get(m["type"], 0) + 1
        sym[m["symbol"]] = sym.get(m["symbol"], 0) + 1
    return {
        "pylint_score": round(data["statistics"]["score"], 2),
        "pylint_messages": len(msgs),
        "pylint_by_type": dict(sorted(cat.items())),
        "duplicate_code_blocks": sym.get("duplicate-code", 0),
        "pylint_top_symbols": dict(sorted(sym.items(), key=lambda kv: -kv[1])[:10]),
    }


def bandit_metrics(repo):
    res = run(["bandit", "-r", SRC, "-x", "zinnia/tests,zinnia/migrations", "-f", "json", "-q"], repo)
    data = json.loads(res.stdout)
    sev = {}
    for r in data["results"]:
        sev[r["issue_severity"]] = sev.get(r["issue_severity"], 0) + 1
    return {"bandit_total": len(data["results"]), "bandit_by_severity": sev,
            "bandit_issues": [f'{r["test_id"]} {r["filename"]}:{r["line_number"]}'
                              for r in data["results"]]}


def main():
    repo, out = Path(sys.argv[1]), Path(sys.argv[2])
    snap = {}
    for fn in (radon_metrics, flake8_metrics, pylint_metrics, bandit_metrics):
        snap.update(fn(repo))
    out.write_text(json.dumps(snap, indent=2))
    print(json.dumps(snap, indent=2))


if __name__ == "__main__":
    main()
