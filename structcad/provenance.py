# -*- coding: utf-8 -*-
"""Provenance / freshness gate: every deliverable must come from a fresh GSSAP run.

Principle: the toolkit must *compute*, not replay old results.  Before generating any
document, record ``since = time.time()``; run GSSAP; then ``create_manifest()`` hashes the
core outputs, checks that every required output exists, is non-empty and was modified
after ``since``.  ``verify_manifest()`` re-checks the manifest later (e.g. inside the QA
gate) so stale/copied outputs can never pass as a fresh run.
"""
import hashlib
import json
import os
import time

CORE_OUTPUT_SUFFIXES = [
    "_结构信息.txt", "_周期和地震作用.txt", "_结构位移.txt", "_水平力效应验算.txt",
    "_超筋超限警告.txt", "_梁柱坐标.txt", "_调整后基本组合内力.txt", "_墙柱底内力包络.txt",
    "_gsp_design.db",
]
SCHEMA = "structcad-run-manifest/1"


def _iso(ts):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(ts)) if ts else None


def _sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def parse_since(value):
    """accept epoch seconds (int/float/numeric str) or ISO string 'YYYY-MM-DD[THH:MM:SS]'."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    try:
        return float(s)
    except ValueError:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return time.mktime(time.strptime(s, fmt))
        except ValueError:
            continue
    raise ValueError("unsupported time format: %r (use epoch seconds or YYYY-MM-DD[THH:MM:SS])" % value)


def find_outputs(prj):
    """paths of the core GSSAP output files expected next to ``prj``."""
    pdir = os.path.dirname(os.path.abspath(prj))
    base = os.path.splitext(os.path.basename(prj))[0]
    return [os.path.join(pdir, base + suf) for suf in CORE_OUTPUT_SUFFIXES]


def model_files(prj):
    """key model/input files (project index, geometry, gsgen command files)."""
    pdir = os.path.dirname(os.path.abspath(prj))
    base = os.path.splitext(os.path.basename(prj))[0]
    out = []
    for fn in sorted(os.listdir(pdir)):
        low = fn.lower()
        if fn in (base + ".prj", base + ".gsp") or low.startswith("gsgen_") and low.endswith(".cmd"):
            p = os.path.join(pdir, fn)
            if os.path.isfile(p):
                st = os.stat(p)
                out.append({"name": fn, "size": st.st_size, "mtime": st.st_mtime, "mtime_iso": _iso(st.st_mtime),
                            "sha256": _sha256(p)})
    return out


def collect(prj, since=None, tolerance=2.0):
    """inspect GSSAP outputs: existence, size, mtime, freshness and sha256."""
    rows, ok = [], True
    for p in find_outputs(prj):
        r = {"path": p, "name": os.path.basename(p)}
        if os.path.isfile(p):
            st = os.stat(p)
            r.update(exists=True, size=st.st_size, mtime=st.st_mtime, mtime_iso=_iso(st.st_mtime),
                     sha256=_sha256(p), nonempty=st.st_size > 0)
            r["fresh"] = True if since is None else (st.st_mtime + tolerance >= since)
            ok = ok and r["fresh"] and r["nonempty"]
        else:
            r.update(exists=False, size=0, fresh=False, nonempty=False)
            ok = False
        rows.append(r)
    return {"prj": os.path.abspath(prj), "since": since, "since_iso": _iso(since), "ok": ok, "outputs": rows}


def create_manifest(prj, since=None, out_path=None, metrics=None, qa_report=None, note=""):
    """write run_manifest.json; returns the manifest dict (``fresh_ok`` tells whether outputs are fresh)."""
    since_ts = parse_since(since) if since is not None else None
    info = collect(prj, since=since_ts)
    man = {
        "schema": SCHEMA,
        "created": time.time(),
        "created_iso": _iso(time.time()),
        "prj": os.path.abspath(prj),
        "since": since_ts,
        "since_iso": _iso(since_ts),
        "fresh_ok": info["ok"],
        "outputs": info["outputs"],
        "model_files": model_files(prj),
        "metrics": metrics,
        "qa_report": qa_report,
        "note": note,
    }
    out_path = out_path or os.path.join(os.path.dirname(os.path.abspath(prj)), "run_manifest.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
    man["manifest_path"] = os.path.abspath(out_path)
    return man


def verify_manifest(manifest_path, tolerance=2.0):
    """re-verify a manifest: outputs exist, non-empty, hashes unchanged and mtime >= since."""
    violations = []
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            man = json.load(f)
    except Exception as e:
        return {"ok": False, "violations": [{"check": "manifest", "detail": "cannot read: %s" % e}]}
    if man.get("schema") != SCHEMA:
        violations.append({"check": "schema", "detail": "unexpected schema %r" % man.get("schema")})
    if not man.get("fresh_ok"):
        violations.append({"check": "fresh_ok", "detail": "manifest was created with stale/missing outputs"})
    since = man.get("since")
    outs = man.get("outputs") or []
    if not outs:
        violations.append({"check": "outputs", "detail": "manifest lists no GSSAP outputs"})
    for o in outs:
        p = o.get("path")
        if not p or not os.path.isfile(p):
            violations.append({"check": "missing", "name": o.get("name")})
            continue
        st = os.stat(p)
        if st.st_size <= 0:
            violations.append({"check": "empty", "name": o.get("name")})
        if since is not None and st.st_mtime + tolerance < since:
            violations.append({"check": "stale", "name": o.get("name"),
                               "mtime": _iso(st.st_mtime), "since": man.get("since_iso")})
        if o.get("sha256") and _sha256(p) != o["sha256"]:
            violations.append({"check": "changed", "name": o.get("name"),
                               "detail": "output changed after manifest was written"})
    return {"ok": not violations, "violations": violations, "prj": man.get("prj"),
            "created_iso": man.get("created_iso"), "since_iso": man.get("since_iso"),
            "outputs": len(outs), "metrics": man.get("metrics")}


def format_report(rep):
    lines = ["provenance: %s" % ("PASS" if rep.get("ok") else "FAIL")]
    if rep.get("prj"):
        lines.append("  prj=%s created=%s since=%s outputs=%s" % (rep.get("prj"), rep.get("created_iso"),
                                                                  rep.get("since_iso"), rep.get("outputs")))
    for v in rep.get("violations", []):
        lines.append("  VIOLATION %s" % json.dumps(v, ensure_ascii=False))
    return "\n".join(lines)
