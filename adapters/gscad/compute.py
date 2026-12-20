# -*- coding: utf-8 -*-
"""GSCAD headless compute chain: license activation + GSSAP run.

Public API:
  license_state() -> dict            read C:\\GSCAD\\steelize.ini
  ensure_license() -> dict           activate via GsMainExNet -login gscloud if needed
  run_gssap(prj, timeout=300) -> dict  run sscad64 -> NSSlab64 /close -> GSSap64 /c 1 (hidden desktop)
  outputs(prj) -> list[dict]         list files in project dir
"""
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("STRUCTCAD_WORK", os.path.join(os.path.expanduser("~"), ".structcad"))
GSCAD = os.environ.get("GSCAD_HOME", r"C:\GSCAD")
PAT = os.path.join(GSCAD, "gscad.pat")
STEELIZE = os.path.join(GSCAD, "steelize.ini")
LOGDIR = os.path.join(ROOT, "logs")
os.makedirs(LOGDIR, exist_ok=True)
for _p in (HERE, os.path.join(os.path.dirname(HERE), "uia_agent")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

AGENT = os.environ.get("STRUCTCAD_UIA_URL", "http://127.0.0.1:8765").rstrip("/")
UIA_TASK = os.environ.get("STRUCTCAD_UIA_TASK", "StructCadUiaAgent")


def _ping(timeout=2):
    try:
        with urllib.request.urlopen(AGENT + "/ping", timeout=timeout) as r:
            return True
    except Exception:
        return False


def ensure_agent(wait=15.0):
    """Make sure the elevated UI agent is alive (restart scheduled task if not)."""
    if _ping():
        return True
    import subprocess
    subprocess.run(["schtasks", "/run", "/tn", UIA_TASK], capture_output=True)
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(0.5)
        if _ping(1):
            return True
    return False


def write_pat(text):
    with open(PAT, "wb") as f:
        f.write(text.encode("gbk"))


def read_pat():
    with open(PAT, "rb") as f:
        return f.read().decode("gbk", "replace")


def license_state():
    d = {}
    if os.path.exists(STEELIZE):
        txt = open(STEELIZE, "rb").read().decode("gbk", "replace")
        for ln in txt.splitlines():
            if "=" in ln and not ln.startswith("["):
                k, v = ln.split("=", 1)
                if k in ("GSSAP", "PFSTEEL", "SSLAB", "DOGFLAG", "STEELIZE"):
                    d[k] = v.strip()
    return d


def ensure_license(verbose=False):
    """If GSSAP != 300, run GsMainExNet -login gscloud elevated (agent) and wait."""
    st = license_state()
    if st.get("GSSAP") == "300":
        return st
    if not ensure_agent():
        raise RuntimeError("elevated UI agent unavailable")
    from ui import ui
    # gscad.pat must be a single prj path line for the login launcher
    prjs = _find_prjs()
    pat_prj = os.environ.get("STRUCTCAD_PRJ") or (prjs[0] if prjs else None)
    if not pat_prj:
        raise RuntimeError("no .prj found under %s\\PRJ; set STRUCTCAD_PRJ" % GSCAD)
    old_pat = read_pat()
    write_pat(pat_prj)
    try:
        r = ui("spawn", exe=os.path.join(GSCAD, "GsMainExNet.exe"), args=["-login", "gscloud"],
               cwd=GSCAD, wait=6.0)
        pid = r.get("pid")
        time.sleep(0.5)
        st = license_state()
        if pid:
            try:
                ui("kill", pid=pid)
            except Exception:
                pass
    finally:
        write_pat(old_pat)
    if verbose:
        print("license after activate:", st)
    return st


def _find_prjs():
    out = []
    base = os.path.join(GSCAD, "PRJ")
    if os.path.isdir(base):
        for dp, _, fns in os.walk(base):
            for fn in fns:
                if fn.lower().endswith(".prj"):
                    out.append(os.path.join(dp, fn))
    return out


def run_gssap(prj, timeout=300, tag=None, verbose=False):
    """Run the one-step headless pipeline for prj (full path to .prj).

    Delegates to pipeline.run_pipeline (evidence-based completion + deterministic
    teardown + structured result collection). Returns a backward-compatible dict
    with ok/steps/elapsed/files plus completion/cleanup/metrics/report.
    """
    from pipeline import run_pipeline
    rep = run_pipeline(prj, timeout=timeout, verbose=verbose, metrics=True)
    return {"ok": rep["ok"], "prj": rep["prj"], "steps": rep["steps"],
            "elapsed": rep.get("elapsed_s"), "files": [f["name"] for f in rep.get("files", [])],
            "completion": rep.get("completion"), "cleanup": rep.get("cleanup"),
            "metrics": rep.get("metrics"), "report": rep, "errors": rep.get("errors")}


def outputs(prj):
    """List files in the project dir, sorted by mtime."""
    pdir = os.path.dirname(os.path.abspath(prj))
    out = []
    if not os.path.isdir(pdir):
        return out
    for fn in os.listdir(pdir):
        p = os.path.join(pdir, fn)
        if os.path.isfile(p):
            st = os.stat(p)
            out.append({"name": fn, "size": st.st_size, "mtime": st.st_mtime})
    out.sort(key=lambda x: x["mtime"])
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import json
    if len(sys.argv) < 2:
        print("usage: compute.py <prj> [timeout]")
        sys.exit(1)
    prj = sys.argv[1]
    to = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    print("license:", ensure_license(verbose=True))
    res = run_gssap(prj, timeout=to, verbose=True)
    print(json.dumps({"ok": res["ok"], "elapsed": res["elapsed"], "steps": res["steps"]}, ensure_ascii=False, indent=1))
    print("files:", len(res["files"]))
