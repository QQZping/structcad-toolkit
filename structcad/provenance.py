# -*- coding: utf-8 -*-
"""Provenance / freshness gate: every deliverable must come from a fresh model + GSSAP run.

Principle: the toolkit must *compute from scratch*, not replay old results.  Before modeling,
record ``since = time.time()``; rebuild the model with GsGen (writes a new ``gsgen_*.cmd`` and
updates ``.prj/.gsp``); run GSSAP; then ``create_manifest()`` hashes the model files and the
9 core outputs, checks that every required file exists, is non-empty and was modified after
``since``.  ``fresh_ok`` requires BOTH fresh outputs AND a fresh model:

* outputs: 9 core GSSAP output files exist, non-empty, mtime >= since;
* model:   ``.prj`` and ``.gsp`` exist, non-empty, mtime >= since, AND at least one
  ``gsgen_*.cmd`` written after ``since`` (proves the model was rebuilt in this run, not
  just recomputed on an old project).

``verify_manifest()`` re-checks the manifest later (e.g. inside the QA gate) so stale/copied
outputs or an old model can never pass as a fresh run.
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
SCHEMA = "structcad-run-manifest/2"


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


def model_files(prj, since=None, tolerance=2.0):
    """key model/input files (.prj, .gsp, gsgen_*.cmd) with size, mtime, sha256 and freshness."""
    pdir = os.path.dirname(os.path.abspath(prj))
    base = os.path.splitext(os.path.basename(prj))[0]
    out = []
    for fn in sorted(os.listdir(pdir)):
        low = fn.lower()
        if fn in (base + ".prj", base + ".gsp") or (low.startswith("gsgen_") and low.endswith(".cmd")):
            p = os.path.join(pdir, fn)
            if os.path.isfile(p):
                st = os.stat(p)
                out.append({"name": fn, "size": st.st_size, "mtime": st.st_mtime, "mtime_iso": _iso(st.st_mtime),
                            "sha256": _sha256(p),
                            "fresh": True if since is None else (st.st_mtime + tolerance >= since)})
    return out


def model_status(prj, since=None, tolerance=2.0):
    """prove the model was rebuilt for this run (not an old .prj/.gsp reused with a new compute)."""
    pdir = os.path.dirname(os.path.abspath(prj))
    base = os.path.splitext(os.path.basename(prj))[0]
    files = model_files(prj, since=since, tolerance=tolerance)
    by = {f["name"]: f for f in files}
    prj_f = by.get(base + ".prj")
    gsp_f = by.get(base + ".gsp")
    prj_fresh = bool(prj_f and prj_f["size"] > 0 and prj_f["fresh"])
    gsp_fresh = bool(gsp_f and gsp_f["size"] > 0 and gsp_f["fresh"])
    cmds = [f for f in files if f["name"].lower().startswith("gsgen_")]
    new_cmds = [f["name"] for f in cmds if f["fresh"]]
    ok = prj_fresh and gsp_fresh and len(new_cmds) >= 1
    return {"ok": ok, "prj_fresh": prj_fresh, "gsp_fresh": gsp_fresh,
            "gsgen_new": new_cmds, "gsgen_total": len(cmds), "files": files}


def collect(prj, since=None, tolerance=2.0):
    """inspect GSSAP outputs and model files: existence, size, mtime, freshness and sha256."""
    rows, outputs_ok = [], True
    for p in find_outputs(prj):
        r = {"path": p, "name": os.path.basename(p)}
        if os.path.isfile(p):
            st = os.stat(p)
            r.update(exists=True, size=st.st_size, mtime=st.st_mtime, mtime_iso=_iso(st.st_mtime),
                     sha256=_sha256(p), nonempty=st.st_size > 0)
            r["fresh"] = True if since is None else (st.st_mtime + tolerance >= since)
            outputs_ok = outputs_ok and r["fresh"] and r["nonempty"]
        else:
            r.update(exists=False, size=0, fresh=False, nonempty=False)
            outputs_ok = False
        rows.append(r)
    m = model_status(prj, since=since, tolerance=tolerance)
    return {"prj": os.path.abspath(prj), "since": since, "since_iso": _iso(since),
            "ok": outputs_ok and m["ok"], "outputs_ok": outputs_ok, "model_ok": m["ok"],
            "outputs": rows, "model": {k: v for k, v in m.items() if k != "files"},
            "model_files": m["files"]}


def create_manifest(prj, since=None, out_path=None, metrics=None, qa_report=None, note=""):
    """write run_manifest.json; ``fresh_ok`` = fresh outputs AND freshly rebuilt model."""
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
        "outputs_ok": info["outputs_ok"],
        "model_ok": info["model_ok"],
        "outputs": info["outputs"],
        "model": info["model"],
        "model_files": info["model_files"],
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
    """re-verify a manifest: outputs + model exist, are non-empty, hashes unchanged and fresh."""
    violations = []
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            man = json.load(f)
    except Exception as e:
        return {"ok": False, "violations": [{"check": "manifest", "detail": "cannot read: %s" % e}]}
    if man.get("schema") != SCHEMA:
        violations.append({"check": "schema",
                           "detail": "expected %s, got %r (regenerate manifest; older manifests do not prove "
                                     "model freshness)" % (SCHEMA, man.get("schema"))})
    if not man.get("fresh_ok"):
        violations.append({"check": "fresh_ok", "detail": "manifest was created with stale/missing outputs or model"})
    if man.get("model_ok") is False:
        violations.append({"check": "model_ok", "detail": "manifest was created with a stale/missing model"})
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
    # ---- model freshness: .prj/.gsp rebuilt after since + at least one new gsgen_*.cmd ----
    prj = man.get("prj") or ""
    pdir = os.path.dirname(prj)
    base = os.path.splitext(os.path.basename(prj))[0]
    mfiles = man.get("model_files") or []
    mby = {}
    if not mfiles:
        violations.append({"check": "model_missing", "detail": "manifest lists no model files"})
    for mf in mfiles:
        name = mf.get("name")
        mby[name] = mf
        p = os.path.join(pdir, name) if name else None
        if not p or not os.path.isfile(p):
            violations.append({"check": "model_missing", "name": name})
            continue
        if mf.get("sha256") and _sha256(p) != mf["sha256"]:
            violations.append({"check": "model_changed", "name": name})
        if since is not None and name in (base + ".prj", base + ".gsp"):
            st = os.stat(p)
            if st.st_size <= 0:
                violations.append({"check": "model_empty", "name": name})
            if st.st_mtime + tolerance < since:
                violations.append({"check": "model_stale", "name": name,
                                   "mtime": _iso(st.st_mtime), "since": man.get("since_iso")})
    for key, label in ((base + ".prj", "project index"), (base + ".gsp", "geometry data")):
        ent = mby.get(key)
        if ent is None:
            violations.append({"check": "model_missing", "name": key,
                               "detail": "%s not listed in manifest" % label})
        elif not ent.get("fresh"):
            violations.append({"check": "model_stale", "name": key,
                               "detail": "%s was not rebuilt after since" % label})
    fresh_cmds = [n for n, mf in mby.items() if n and n.lower().startswith("gsgen_") and mf.get("fresh")]
    if not fresh_cmds:
        violations.append({"check": "model_no_new_gsgen",
                           "detail": "no gsgen_*.cmd written after since (model was not rebuilt in this run)"})
    model_ok = not any(v["check"].startswith("model") for v in violations)
    return {"ok": not violations, "violations": violations, "prj": man.get("prj"),
            "created_iso": man.get("created_iso"), "since_iso": man.get("since_iso"),
            "outputs": len(outs), "model_ok": model_ok, "model": man.get("model"),
            "metrics": man.get("metrics")}


def format_report(rep):
    lines = ["provenance: %s" % ("PASS" if rep.get("ok") else "FAIL")]
    if rep.get("prj"):
        lines.append("  prj=%s created=%s since=%s outputs=%s" % (rep.get("prj"), rep.get("created_iso"),
                                                                  rep.get("since_iso"), rep.get("outputs")))
    md = rep.get("model")
    if md:
        lines.append("  model: %s (prj_fresh=%s gsp_fresh=%s new_gsgen=%s)" % (
            "PASS" if md.get("ok") else "FAIL", md.get("prj_fresh"), md.get("gsp_fresh"), md.get("gsgen_new")))
    for v in rep.get("violations", []):
        lines.append("  VIOLATION %s" % json.dumps(v, ensure_ascii=False))
    return "\n".join(lines)
