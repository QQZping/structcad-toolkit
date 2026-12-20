# -*- coding: utf-8 -*-
"""One-step unattended GSCAD compute pipeline.

    preprocess (sscad64) -> slab close (NSSlab64 /close) -> GSSAP (/c 1)
    -> evidence-based completion -> deterministic teardown -> result collection

Usage:
    from pipeline import run_pipeline
    report = run_pipeline(r"C:\\GSCAD\\PRJ\\T_XXX\\Frame.prj")
CLI:
    python pipeline.py <prj> [--timeout 180] [--result-dir DIR] [--out FILE] [--verbose]
"""
import argparse
import ctypes
import glob
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("STRUCTCAD_WORK", os.path.join(os.path.expanduser("~"), ".structcad"))
GSCAD = os.environ.get("GSCAD_HOME", r"C:\GSCAD")
PAT = os.path.join(GSCAD, "gscad.pat")
LOGDIR = os.path.join(ROOT, "logs")
HIDDEN = os.path.join(HERE, "hidden_run.py")
PY = os.environ.get("STRUCTCAD_PYTHON", sys.executable)
RESULT_DIR = os.path.join(ROOT, "results")
os.makedirs(LOGDIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)

for _p in (HERE, os.path.join(os.path.dirname(HERE), "uia_agent")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import compute  # noqa: E402
from ui import ui  # noqa: E402
from results import collect_metrics  # noqa: E402

TRACKED_EXES = {"gssap64.exe", "sscad64.exe", "nsslab64.exe", "npfsteel.exe", "npfsteel64.exe",
                "found64.exe", "found.exe", "gsmainexnet.exe"}
PREFLIGHT_EXES = {"gssap64.exe", "sscad64.exe", "nsslab64.exe", "npfsteel.exe", "npfsteel64.exe",
                  "found64.exe", "found.exe"}
CORE_EVIDENCE_SUFFIXES = [
    "_结构信息.txt", "_周期和地震作用.txt", "_结构位移.txt", "_水平力效应验算.txt",
    "_超筋超限警告.txt", "_梁柱坐标.txt", "_调整后基本组合内力.txt", "_墙柱底内力包络.txt",
    "_gsp_design.db",
]


# ---------------------------------------------------------------------------
# process / file helpers
# ---------------------------------------------------------------------------
def _procs():
    res = ui("procs")
    p = res.get("procs") or []
    if isinstance(p, dict):
        p = [p]
    return p


def _kill(pid):
    try:
        return ui("kill", pid=int(pid))
    except Exception as e:
        return {"ok": False, "out": str(e)}


def _pid_alive(pid):
    try:
        import psutil
        return psutil.pid_exists(int(pid))
    except Exception:
        return False


def _read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _file_info(path, since=None):
    if not os.path.isfile(path):
        return {"name": os.path.basename(path), "exists": False, "size": 0, "updated": False}
    st = os.stat(path)
    info = {"name": os.path.basename(path), "exists": True, "size": st.st_size,
            "mtime": st.st_mtime, "mtime_str": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime))}
    info["nonempty"] = st.st_size > 0
    if since is not None:
        info["updated"] = st.st_mtime + 1e-3 >= since
    return info


def _lock_state(path):
    """Return 'unlocked' if we can open the file with no sharing, else 'LOCKED'/'missing'."""
    if not os.path.isfile(path):
        return "missing"
    GENERIC_READ = 0x80000000
    OPEN_EXISTING = 3
    INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
    k32 = ctypes.windll.kernel32
    k32.CreateFileW.restype = ctypes.c_void_p
    k32.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32,
                                ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
    h = k32.CreateFileW(path, GENERIC_READ, 0, None, OPEN_EXISTING, 0x80, None)
    if h is None or h == INVALID_HANDLE_VALUE:
        err = k32.GetLastError()
        return "LOCKED(err=%s)" % err
    k32.CloseHandle(ctypes.c_void_p(h))
    return "unlocked"


def _rc_note(rc):
    try:
        from model import rc_note
        return rc_note(rc)
    except Exception:
        return ""


def _clean_recovery(pdir):
    """Remove GSCAD's crash-recovery backup ('Back' folder).

    After an interrupted / crashed run GSCAD leaves ``<prj_dir>/Back``; the next sscad64
    start then opens the modal '工程恢复' dialog, which the auto-clicker keeps confirming
    forever.  Removing the folder before preprocessing avoids that hang.
    """
    removed = []
    back = os.path.join(pdir, "Back")
    if os.path.isdir(back):
        shutil.rmtree(back, ignore_errors=True)
        removed.append(back)
    return removed


def _dialog_errors(logpath, limit=4):
    """last non-progress dialog lines (title/text) recorded by hidden_run for a step."""
    out = []
    try:
        with open(logpath, "r", encoding="utf-8", errors="replace") as f:
            for ln in f:
                if " DIALOG " in ln and "GSSAP-广厦" not in ln:
                    out.append(ln.strip()[:260])
    except Exception:
        pass
    return out[-limit:]


def _cleanup_stale():
    killed = []
    procs = _procs()
    for p in procs:
        name = str(p.get("Name") or "").lower()
        pid = int(p.get("ProcessId") or 0)
        if name in PREFLIGHT_EXES and pid:
            r = _kill(pid)
            killed.append({"pid": pid, "name": p.get("Name"), "ok": bool(r.get("ok"))})
    if killed:
        time.sleep(0.5)
    baseline = set()
    for p in _procs():
        name = str(p.get("Name") or "").lower()
        if name in TRACKED_EXES and int(p.get("ProcessId") or 0):
            baseline.add(int(p["ProcessId"]))
    return killed, baseline


def _cleanup_new(baseline):
    killed = []
    for p in _procs():
        name = str(p.get("Name") or "").lower()
        pid = int(p.get("ProcessId") or 0)
        if name in TRACKED_EXES and pid and pid not in baseline:
            r = _kill(pid)
            killed.append({"pid": pid, "name": p.get("Name"), "ok": bool(r.get("ok"))})
    if killed:
        time.sleep(0.5)
    residual = []
    for p in _procs():
        name = str(p.get("Name") or "").lower()
        pid = int(p.get("ProcessId") or 0)
        if name in TRACKED_EXES and pid and pid not in baseline:
            residual.append({"pid": pid, "name": p.get("Name"), "command": p.get("CommandLine")})
    return killed, residual


# ---------------------------------------------------------------------------
# managed hidden run (spawn runner through elevated agent, poll status file)
# ---------------------------------------------------------------------------
def _run_managed(exe, args, cwd, log, timeout, status_path, *, evidence=None, verbose=False):
    for p in (log, status_path):
        if os.path.exists(p):
            try:
                os.remove(p)
            except Exception:
                pass
    cmd = [HIDDEN, "--exe", exe, "--cwd", cwd, "--timeout", str(timeout), "--log", log,
           "--status", status_path]
    if evidence:
        cmd += ["--done-dir", evidence["dir"],
                "--done-files", ";".join(evidence.get("files") or []),
                "--done-since", "%.6f" % evidence.get("since", 0.0),
                "--done-stable", str(evidence.get("stable", 1.5)),
                "--done-min-size", "1",
                "--graceful-wait", str(evidence.get("graceful_wait", 3.0))]
        if evidence.get("floor_prefix"):
            cmd += ["--done-floor-prefix", evidence["floor_prefix"]]
    cmd += ["--"] + list(args or [])
    t0 = time.time()
    res = ui("spawn", exe=PY, args=cmd, cwd=ROOT, wait=0.25)
    runner_pid = int(res.get("pid") or 0)
    deadline = time.time() + float(timeout) + 25.0
    status = None
    timed_out = False
    while time.time() < deadline:
        status = _read_json(status_path)
        if status and status.get("state") == "finished":
            break
        if runner_pid and time.time() - t0 > 1.5 and not _pid_alive(runner_pid):
            status = _read_json(status_path)
            if status and status.get("state") == "finished":
                break
            time.sleep(0.4)
            status = _read_json(status_path)
            if status and status.get("state") == "finished":
                break
            break
        time.sleep(0.15)
    else:
        timed_out = True
    if timed_out or not status or status.get("state") != "finished":
        # watchdog: stop runner and whatever target it started
        if runner_pid and _pid_alive(runner_pid):
            _kill(runner_pid)
        status = status or {}
        status.setdefault("stop_mode", "watchdog_timeout" if timed_out else "runner_lost")
        status["state"] = "finished"
        status["error"] = status.get("error") or (
            "pipeline watchdog timeout after %.0fs" % (float(timeout) + 25) if timed_out
            else "runner ended without finished status")
        status["target_exited"] = bool(status.get("target_pid") and not _pid_alive(status["target_pid"]))
    status["runner_pid"] = runner_pid
    status["log"] = log
    status["runner_elapsed_s"] = round(time.time() - t0, 2)
    if verbose:
        print("  [%s] state=%s stop=%s progress=%s%% evidence=%s elapsed=%.1fs" % (
            os.path.basename(exe), status.get("state"), status.get("stop_mode"),
            status.get("progress"), status.get("evidence_ok"), status["runner_elapsed_s"]))
    return status


def _wait_glob_files(pdir, prefix, since, required_floors=None, settle=0.8):
    """Wait briefly for per-floor result files to appear/update; returns sorted info list."""
    t0 = time.time()
    rx = re.compile(re.escape(prefix) + r"_层(\d+)构件截面计算结果\.txt$")
    files = []
    while time.time() - t0 < settle:
        files = []
        for p in glob.glob(os.path.join(pdir, prefix + "_层*构件截面计算结果.txt")):
            b = os.path.basename(p)
            m = rx.match(b)
            if not m:
                continue
            info = _file_info(p, since)
            info["floor"] = int(m.group(1))
            files.append(info)
        files.sort(key=lambda x: x["floor"])
        if required_floors and len(files) >= required_floors:
            break
        time.sleep(0.15)
    return files


def _parse_floor_count(pdir, prefix):
    p = os.path.join(pdir, prefix + "_结构信息.txt")
    if not os.path.isfile(p):
        return None
    try:
        txt = open(p, "rb").read().decode("gbk", "replace")
        m = re.search(r"结构总层数\s*[:：]\s*(\d+)", txt)
        return int(m.group(1)) if m else None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# main pipeline
# ---------------------------------------------------------------------------
def run_pipeline(prj_path, *, timeout=180, verbose=False, result_dir=None,
                 write_report=True, metrics=True):
    prj = os.path.abspath(prj_path)
    pdir = os.path.dirname(prj)
    prefix = os.path.splitext(os.path.basename(prj))[0]
    tag = "%s_%s" % (prefix, time.strftime("%H%M%S"))
    t_start = time.time()
    report = {
        "ok": False, "prj": prj, "project": prefix, "project_dir": pdir,
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t_start)),
        "completion": {}, "steps": [], "cleanup": {}, "errors": [],
    }
    core_files = [prefix + s for s in CORE_EVIDENCE_SUFFIXES]

    def fail(msg):
        report["errors"].append(msg)

    try:
        if not os.path.isfile(prj):
            raise RuntimeError("project file not found: " + prj)
        if not compute.ensure_agent():
            raise RuntimeError("elevated agent unavailable")
        compute.ensure_license(verbose=verbose)

        # ---- preflight: remove stale GSCAD compute processes ----
        pre_killed, baseline = _cleanup_stale()
        report["cleanup"]["preflight_killed"] = pre_killed
        report["cleanup"]["baseline_pids"] = sorted(baseline)
        if verbose and pre_killed:
            print("  preflight killed:", pre_killed)

        # ============ step 1: sscad64 preprocess ============
        report["cleanup"]["recovery_removed"] = _clean_recovery(pdir)
        compute.write_pat(prj + "\r\nGSSAP\r\n")
        t1 = time.time()
        st1 = _run_managed(
            os.path.join(GSCAD, "sscad64.exe"), [], GSCAD,
            os.path.join(LOGDIR, "run_%s_sscad.log" % tag), 90,
            os.path.join(LOGDIR, "status_%s_sscad.json" % tag), verbose=verbose)
        # sscad64 emits .gsp and .S1; .slb is emitted by the NSSlab /close step
        p1_files = [_file_info(os.path.join(pdir, prefix + ext), t1 - 0.05)
                    for ext in (".gsp", ".S1")]
        p1_ok = (st1.get("state") == "finished" and st1.get("target_exited") and
                 st1.get("exit_code") == 0 and all(f["exists"] and f["nonempty"] and f["updated"] for f in p1_files))
        report["steps"].append({
            "name": "preprocess_sscad64", "exe": "sscad64.exe", "args": [],
            "ok": p1_ok, "exit_code": st1.get("exit_code"), "stop_mode": st1.get("stop_mode"),
            "target_exited": st1.get("target_exited"), "elapsed_s": round(time.time() - t1, 2),
            "log": st1.get("log"), "outputs": p1_files,
        })
        if verbose:
            print("  preprocess ok=%s files=%s" % (p1_ok, [f["name"] + ":" + str(f["size"]) for f in p1_files]))
        if not p1_ok:
            rc1 = st1.get("exit_code")
            extra = _rc_note(rc1) if rc1 not in (None, 0) else ""
            dlgs = _dialog_errors(st1.get("log") or "")
            fail("preprocess failed: sscad64 exit=%s%s target_exited=%s outputs=%s dialogs=%s" % (
                rc1, (" (" + extra + ")") if extra else "", st1.get("target_exited"),
                [(f["name"], f["exists"], f.get("size"), f.get("updated")) for f in p1_files], dlgs))
            raise RuntimeError("preprocess failed")

        # ============ step 2: NSSlab64 /close ============
        compute.write_pat(prj + "\r\nAutoClose\r\n")
        t2 = time.time()
        st2 = _run_managed(
            os.path.join(GSCAD, "NSSlab64.exe"), ["/close"], GSCAD,
            os.path.join(LOGDIR, "run_%s_nsslab.log" % tag), 60,
            os.path.join(LOGDIR, "status_%s_nsslab.json" % tag), verbose=verbose)
        p2_ok = (st2.get("state") == "finished" and st2.get("target_exited") and
                 st2.get("exit_code") == 0)
        report["steps"].append({
            "name": "close_nsslab64", "exe": "NSSlab64.exe", "args": ["/close"],
            "ok": p2_ok, "exit_code": st2.get("exit_code"), "stop_mode": st2.get("stop_mode"),
            "target_exited": st2.get("target_exited"), "elapsed_s": round(time.time() - t2, 2),
            "log": st2.get("log"),
        })
        if not p2_ok:
            fail("NSSlab64 /close failed: exit=%s target_exited=%s" % (
                st2.get("exit_code"), st2.get("target_exited")))

        # ============ step 3: GSSap64 /c 1 with evidence-based completion ============
        t3 = time.time()
        evidence_cfg = {
            "dir": pdir, "files": core_files, "floor_prefix": prefix,
            "since": t3 - 0.05, "stable": 1.5, "graceful_wait": 3.0,
        }
        st3 = _run_managed(
            os.path.join(GSCAD, "GSSap64.exe"), ["/c", "1"], GSCAD,
            os.path.join(LOGDIR, "run_%s_gssap.log" % tag), timeout,
            os.path.join(LOGDIR, "status_%s_gssap.json" % tag),
            evidence=evidence_cfg, verbose=verbose)

        # ---- outer independent evidence verification ----
        core_info = [_file_info(os.path.join(pdir, fn), t3 - 0.05) for fn in core_files]
        nfloor = _parse_floor_count(pdir, prefix)
        floor_info = _wait_glob_files(pdir, prefix, t3 - 0.05, required_floors=nfloor)
        floors_ok = bool(nfloor and len(floor_info) >= nfloor and
                         all(f.get("nonempty") and f.get("updated") for f in floor_info[:nfloor]))
        files_ok = all(f.get("exists") and f.get("nonempty") and f.get("updated") for f in core_info)
        reached_100 = bool(st3.get("reached_100") or (st3.get("progress") or 0) >= 100)
        target_exited = bool(st3.get("target_exited"))
        # verify target pid really gone
        tpid = st3.get("target_pid")
        pid_gone = (not tpid) or (not _pid_alive(tpid))
        stop_mode = st3.get("stop_mode")
        clean_stop = stop_mode in ("graceful", "terminated", "exited") and target_exited and pid_gone
        evidence_ok = bool(reached_100 and files_ok and floors_ok and st3.get("evidence_ok") and clean_stop)

        report["completion"] = {
            "basis": "progress_100 + evidence_files_nonempty_updated + floors_complete + clean_stop",
            "progress_pct": st3.get("progress"),
            "reached_100": reached_100,
            "evidence_ok": evidence_ok,
            "stop_mode": stop_mode,
            "target_pid": tpid,
            "target_exited": target_exited,
            "target_pid_gone": pid_gone,
            "exit_code": st3.get("exit_code"),
            "runner_elapsed_s": st3.get("runner_elapsed_s"),
            "required_files": core_info,
            "all_required_files_ok": files_ok,
            "floors_expected": nfloor,
            "floor_files_count": len(floor_info),
            "floor_files_ok": floors_ok,
            "floor_files": floor_info,
            "runner_evidence": st3.get("evidence"),
            "runner_error": st3.get("error"),
        }
        report["steps"].append({
            "name": "analyze_gssap64", "exe": "GSSap64.exe", "args": ["/c", "1"],
            "ok": evidence_ok, "exit_code": st3.get("exit_code"), "stop_mode": stop_mode,
            "target_exited": target_exited, "elapsed_s": round(time.time() - t3, 2),
            "log": st3.get("log"), "reached_100": reached_100,
        })
        if not evidence_ok:
            reasons = []
            if not reached_100:
                reasons.append("progress<100")
            if not files_ok:
                reasons.append("core files missing/empty/stale: " + str(
                    [f["name"] for f in core_info if not (f.get("exists") and f.get("nonempty") and f.get("updated"))]))
            if not floors_ok:
                reasons.append("floor files incomplete: expected=%s got=%s" % (nfloor, len(floor_info)))
            if not st3.get("evidence_ok"):
                reasons.append("runner evidence_ok=false")
            if not clean_stop:
                reasons.append("stop not clean: %s exited=%s gone=%s" % (stop_mode, target_exited, pid_gone))
            rc3 = st3.get("exit_code")
            if rc3 not in (None, 0, -9, 2):
                note3 = _rc_note(rc3)
                reasons.append("exit_code=0x%08X%s" % (int(rc3) & 0xFFFFFFFF, (" " + note3) if note3 else ""))
            if st3.get("error"):
                reasons.append("runner: " + str(st3.get("error"))[:200])
            dlgs3 = _dialog_errors(st3.get("log") or "")
            if dlgs3:
                reasons.append("dialogs=" + str(dlgs3))
            fail("GSSAP completion evidence failed: " + "; ".join(reasons))
            raise RuntimeError("GSSAP completion evidence failed")

        if not p2_ok:
            raise RuntimeError("NSSlab64 /close step failed")
        report["ok"] = True

    except Exception as e:
        fail(str(e))
        if verbose:
            print("  pipeline error:", e)
    finally:
        # ---- deterministic teardown & verification ----
        if "baseline_pids" in report["cleanup"]:
            try:
                post_killed, residual = _cleanup_new(report["cleanup"]["baseline_pids"])
            except Exception as e:
                post_killed, residual = [], [{"error": str(e)}]
        else:
            post_killed, residual = [], []
        report["cleanup"]["post_killed"] = post_killed
        report["cleanup"]["residual_processes"] = residual
        report["cleanup"]["no_residual_processes"] = (len(residual) == 0)
        locks = {}
        for ext in (".gsp", ".slb"):
            fn = prefix + ext
            locks[fn] = _lock_state(os.path.join(pdir, fn))
        report["cleanup"]["file_locks"] = locks
        report["cleanup"]["files_unlocked"] = all(v in ("unlocked", "missing") for v in locks.values())
        try:
            compute.write_pat(prj)
            report["cleanup"]["pat_restored"] = True
        except Exception as e:
            report["cleanup"]["pat_restored"] = False
            report["cleanup"]["pat_error"] = str(e)
        if report["cleanup"]["residual_processes"]:
            report["ok"] = False
            fail("residual GSCAD processes: %s" % report["cleanup"]["residual_processes"])
        if not report["cleanup"]["files_unlocked"]:
            report["ok"] = False
            fail("project files still locked: %s" % report["cleanup"]["file_locks"])

        # ---- collect structured results ----
        if metrics:
            try:
                report["metrics"] = collect_metrics(prj)
            except Exception as e:
                report["metrics"] = None
                report["ok"] = False
                fail("result collection failed: %s" % e)
        # output listing
        try:
            outs = []
            for fn in os.listdir(pdir):
                p = os.path.join(pdir, fn)
                if os.path.isfile(p):
                    st = os.stat(p)
                    outs.append({"name": fn, "size": st.st_size, "mtime": st.st_mtime})
            outs.sort(key=lambda x: x["mtime"])
            report["files"] = outs
        except Exception:
            report["files"] = []
        report["elapsed_s"] = round(time.time() - t_start, 2)

        if write_report:
            try:
                rd = result_dir or RESULT_DIR
                os.makedirs(rd, exist_ok=True)
                rp = os.path.join(rd, prefix + "_chain_result.json")
                with open(rp, "w", encoding="utf-8") as f:
                    json.dump(report, f, ensure_ascii=False, indent=1)
                report["report_json"] = rp
                if report.get("metrics"):
                    mp = os.path.join(rd, prefix + "_metrics.json")
                    with open(mp, "w", encoding="utf-8") as f:
                        json.dump(report["metrics"], f, ensure_ascii=False, indent=1)
                    report["metrics_json"] = mp
                # rewrite report with json paths included
                with open(rp, "w", encoding="utf-8") as f:
                    json.dump(report, f, ensure_ascii=False, indent=1)
            except Exception as e:
                report["errors"].append("write report failed: %s" % e)
    return report


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("prj")
    ap.add_argument("--timeout", type=float, default=180)
    ap.add_argument("--result-dir", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    rep = run_pipeline(a.prj, timeout=a.timeout, verbose=a.verbose,
                       result_dir=a.result_dir, write_report=True)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
    brief = {
        "ok": rep["ok"], "prj": rep["prj"], "elapsed_s": rep.get("elapsed_s"),
        "completion": {k: rep.get("completion", {}).get(k) for k in (
            "progress_pct", "reached_100", "evidence_ok", "stop_mode", "target_exited",
            "all_required_files_ok", "floors_expected", "floor_files_count", "floor_files_ok")},
        "cleanup": {k: rep.get("cleanup", {}).get(k) for k in (
            "no_residual_processes", "residual_processes", "file_locks", "files_unlocked", "pat_restored")},
        "summary": (rep.get("metrics") or {}).get("summary"),
        "errors": rep.get("errors"),
        "report_json": rep.get("report_json"),
        "metrics_json": rep.get("metrics_json"),
    }
    print(json.dumps(brief, ensure_ascii=False, indent=1))
    sys.exit(0 if rep["ok"] else 1)
