# -*- coding: utf-8 -*-
"""Run a GUI-subsystem Windows program on an isolated invisible desktop.

- No window ever appears on the interactive desktop.
- Message boxes (#32770) on the hidden desktop are auto-acknowledged (BM_CLICK on first button).
- All dialog texts and window titles are logged for diagnostics.
- Optional evidence-based completion (--done-dir/--done-files/--done-floor-prefix):
  success requires progress reaching 100% AND expected result files present, non-empty,
  timestamped after --done-since, stable for --done-stable seconds. After that the target is
  asked to exit gracefully and terminated only if it does not exit on its own.
- Optional JSON status file (--status) for out-of-process orchestration.

Usage:
  python hidden_run.py --cwd DIR --timeout SEC --log LOGFILE --exe EXE [--args ...]
"""
import argparse
import ctypes
import glob
import json
import os
import re
import sys
import time
from ctypes import wintypes

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

GENERIC_ALL = 0x10000000
DESKTOP_ALL = 0x000F01FF
CREATE_UNICODE_ENVIRONMENT = 0x00000400
STARTF_USESHOWWINDOW = 0x00000001
SW_HIDE = 0
WM_CLOSE = 0x0010
BM_CLICK = 0x00F5


class STARTUPINFOW(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD), ("lpReserved", wintypes.LPWSTR), ("lpDesktop", wintypes.LPWSTR),
        ("lpTitle", wintypes.LPWSTR), ("dwX", wintypes.DWORD), ("dwY", wintypes.DWORD),
        ("dwXSize", wintypes.DWORD), ("dwYSize", wintypes.DWORD), ("dwXCountChars", wintypes.DWORD),
        ("dwYCountChars", wintypes.DWORD), ("dwFillAttribute", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
        ("wShowWindow", wintypes.WORD), ("cbReserved2", wintypes.WORD), ("lpReserved2", ctypes.c_void_p),
        ("hStdInput", wintypes.HANDLE), ("hStdOutput", wintypes.HANDLE), ("hStdError", wintypes.HANDLE),
    ]


class PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = [("hProcess", wintypes.HANDLE), ("hThread", wintypes.HANDLE),
                ("dwProcessId", wintypes.DWORD), ("dwThreadId", wintypes.DWORD)]


def get_text(hwnd):
    n = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 2)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    return buf.value


def get_class(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    return buf.value


def get_pid(hwnd):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def desktop_windows(hdesk):
    out = []

    @EnumWindowsProc
    def cb(hwnd, lparam):
        out.append(hwnd)
        return True

    user32.EnumDesktopWindows(hdesk, cb, 0)
    return out


def child_windows(hwnd):
    out = []

    @EnumWindowsProc
    def cb(h, lparam):
        out.append(h)
        return True

    user32.EnumChildWindows(hwnd, cb, 0)
    return out


def write_json_atomic(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def file_sig(path):
    try:
        st = os.stat(path)
        return {"name": os.path.basename(path), "size": st.st_size, "mtime": st.st_mtime}
    except OSError:
        return None


def check_evidence(done_dir, done_files, floor_prefix, since, min_size):
    """Check result-file evidence. Returns (ok, detail dict)."""
    missing, stale, empty = [], [], []
    files = {}
    for name in done_files:
        st = file_sig(os.path.join(done_dir, name))
        if st is None:
            missing.append(name)
            continue
        if st["size"] < min_size:
            empty.append(name)
            continue
        if since and st["mtime"] + 1e-3 < since:
            stale.append(name)
            continue
        files[name] = {"size": st["size"], "mtime": st["mtime"]}

    floors_expected = None
    floor_files = {}
    floor_missing = []
    if floor_prefix:
        info_path = os.path.join(done_dir, floor_prefix + "_结构信息.txt")
        nfloor = None
        if os.path.isfile(info_path):
            try:
                txt = open(info_path, "rb").read().decode("gbk", "replace")
                m = re.search(r"结构总层数\s*[:：]\s*(\d+)", txt)
                if m:
                    nfloor = int(m.group(1))
            except Exception:
                nfloor = None
        floors_expected = nfloor
        pat = os.path.join(done_dir, floor_prefix + "_层*构件截面计算结果.txt")
        rx = re.compile(re.escape(floor_prefix) + r"_层(\d+)构件截面计算结果\.txt$")
        for p in glob.glob(pat):
            base = os.path.basename(p)
            mm = rx.match(base)
            if not mm:
                continue
            fi = int(mm.group(1))
            st = file_sig(p)
            if st is None or st["size"] < min_size:
                continue
            if since and st["mtime"] + 1e-3 < since:
                continue
            floor_files[fi] = {"size": st["size"], "mtime": st["mtime"]}
        if nfloor:
            for i in range(1, nfloor + 1):
                if i not in floor_files:
                    floor_missing.append(i)

    ok = (not missing and not stale and not empty and not floor_missing
          and (floors_expected is None or floors_expected > 0 if floor_prefix else True))
    detail = {
        "files_ok": len(files),
        "missing": missing[:20],
        "empty": empty[:20],
        "stale": stale[:20],
        "floors_expected": floors_expected,
        "floor_files_ok": sorted(floor_files),
        "floor_files_missing": floor_missing[:30],
        "files": files,
    }
    return ok, detail


class Runner:
    def __init__(self, logpath):
        self.logpath = logpath
        self.seen = set()
        self.progress = 0
        self.reached_100 = False
        self.last_progress_text = ""
        self.click_counts = {}      # (hwnd, texts, button) -> clicks
        self.max_same_clicks = 10   # a modal dialog that survives N clicks is stuck
        self.stuck_dialog = None

    def log(self, msg):
        line = time.strftime("%H:%M:%S") + " " + msg
        try:
            with open(self.logpath, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass

    def handle_dialogs(self, hdesk, root_pid, autook=True, prefer_confirm=False):
        for hwnd in desktop_windows(hdesk):
            pid = get_pid(hwnd)
            cls = get_class(hwnd)
            title = get_text(hwnd)
            vis = bool(user32.IsWindowVisible(hwnd))
            key = (hwnd, title)
            if key not in self.seen:
                self.seen.add(key)
                self.log("WINDOW hwnd=%s pid=%s vis=%s class=%s title=%r" % (hwnd, pid, vis, cls, title))
            if not vis:
                continue
            if cls == "#32770":
                # collect static texts
                texts = []
                buttons = []
                for ch in child_windows(hwnd):
                    c = get_class(ch)
                    t = get_text(ch)
                    if c == "Static" and t:
                        texts.append(t)
                    if c == "Button":
                        buttons.append((ch, t))
                joined = " | ".join(texts)
                if "GSSAP-" in title:
                    mm = re.findall(r"(\d+)\s*%", joined)
                    if mm:
                        pct = int(mm[-1])
                        if pct > self.progress:
                            self.progress = pct
                        if pct >= 100:
                            self.reached_100 = True
                    self.last_progress_text = joined
                dkey = ("dlg", hwnd, tuple(texts))
                if dkey not in self.seen:
                    self.seen.add(dkey)
                    self.log("DIALOG pid=%s title=%r text=%r buttons=%r" % (pid, title, joined, [b[1] for b in buttons]))
                mkey = ("main", hwnd, tuple(texts))
                if ("GSSAP-" in title) and mkey not in self.seen:
                    self.seen.add(mkey)
                    self.log("PROGRESS pid=%s text=%r" % (pid, joined))
                if "100%" in joined:
                    self.reached_100 = True
                names = [t.replace("&", "") for _, t in buttons]
                is_main = ("GSSAP-" in title) or any(n in ("退出", "显示超筋文本", "超筋信息在图形录入中显示") for n in names)
                if autook and buttons and not is_main:
                    pick = None
                    if prefer_confirm:
                        for ch, t in buttons:
                            n = t.replace("&", "")
                            if n in ("是", "Yes", "是(Y)", "确定", "OK", "确定(O)"):
                                pick = ch
                                break
                    if pick is None:
                        # if a Cancel button exists, prefer it (avoid terminating a running job); else OK
                        for ch, t in buttons:
                            n = t.replace("&", "")
                            if n in ("Cancel", "取消"):
                                pick = ch
                                break
                    if pick is None:
                        for ch, t in buttons:
                            n = t.replace("&", "")
                            if n in ("OK", "确定", "是", "Yes", "是(Y)", "确定(O)"):
                                pick = ch
                                break
                    if pick is None:
                        pick = buttons[0][0]
                    ckey = (hwnd, tuple(texts), pick)
                    cnt = self.click_counts.get(ckey, 0) + 1
                    self.click_counts[ckey] = cnt
                    if cnt > self.max_same_clicks:
                        if self.stuck_dialog is None:
                            self.stuck_dialog = {"hwnd": hwnd, "title": title, "text": joined,
                                                 "clicks": cnt - 1}
                            self.log("DIALOG_STUCK hwnd=%s title=%r text=%r clicks=%d (stop clicking)" % (
                                hwnd, title, joined, cnt - 1))
                        continue
                    user32.PostMessageW(pick, BM_CLICK, 0, 0)
                    self.log("CLICKED dialog button hwnd=%s" % pick)


def try_graceful_exit(hdesk, pid, pi, runner, wait):
    """Ask the target process to exit normally. Returns True if it exited."""
    # 1) WM_CLOSE to top-level windows owned by target pid
    for hwnd in desktop_windows(hdesk):
        if get_pid(hwnd) == pid:
            user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
    t = time.time()
    while time.time() - t < wait:
        runner.handle_dialogs(hdesk, pid, prefer_confirm=True)
        if kernel32.WaitForSingleObject(pi.hProcess, 100) == 0:
            return True
    # 2) click the main dialog's "退出" button if present
    for hwnd in desktop_windows(hdesk):
        if get_pid(hwnd) != pid or get_class(hwnd) != "#32770":
            continue
        for ch in child_windows(hwnd):
            if get_class(ch) != "Button":
                continue
            if get_text(ch).replace("&", "") in ("退出", "Exit"):
                user32.PostMessageW(ch, BM_CLICK, 0, 0)
                runner.log("CLICKED exit button hwnd=%s" % ch)
    t = time.time()
    while time.time() - t < 1.5:
        runner.handle_dialogs(hdesk, pid, prefer_confirm=True)
        if kernel32.WaitForSingleObject(pi.hProcess, 100) == 0:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", required=True)
    ap.add_argument("--cwd", default=None)
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--log", required=True)
    ap.add_argument("--idle-exit", type=float, default=0.0,
                    help="if >0: kill process after main window idle for this many seconds")
    ap.add_argument("--stop-on-100", action="store_true",
                    help="if progress reaches 100%% and cwd has no new/changed files for 1.5s, terminate with exit code 0")
    ap.add_argument("--detach", action="store_true", help="spawn on hidden desktop and return immediately")
    ap.add_argument("--desk", default="GsHiddenDesk", help="hidden desktop name")
    # evidence-based completion + status reporting
    ap.add_argument("--status", default=None, help="write JSON status to this path")
    ap.add_argument("--done-dir", default=None, help="project dir to check for result evidence")
    ap.add_argument("--done-files", default="", help="semicolon-separated result filenames required for completion")
    ap.add_argument("--done-floor-prefix", default=None,
                    help="project prefix; requires one non-empty 层N构件截面计算结果 file per floor")
    ap.add_argument("--done-since", type=float, default=0.0, help="required min mtime (epoch) for evidence files")
    ap.add_argument("--done-min-size", type=int, default=1)
    ap.add_argument("--done-stable", type=float, default=1.5)
    ap.add_argument("--graceful-wait", type=float, default=3.0)
    ap.add_argument("args", nargs=argparse.REMAINDER)
    a = ap.parse_args()

    runner = Runner(a.log)
    runner.log("START exe=%s args=%s cwd=%s" % (a.exe, a.args, a.cwd))
    if os.path.exists(a.log + ".tmp"):
        try:
            os.remove(a.log + ".tmp")
        except Exception:
            pass

    done_files = [x.strip() for x in a.done_files.split(";") if x.strip()]
    evidence_mode = bool(a.done_dir and (done_files or a.done_floor_prefix))
    status = {
        "state": "starting", "exe": a.exe, "runner_pid": os.getpid(), "target_pid": None,
        "progress": 0, "reached_100": False, "evidence_ok": False, "evidence": None,
        "stop_mode": None, "target_exited": False, "exit_code": None,
        "started": time.time(), "updated": time.time(), "elapsed": 0.0,
    }

    def flush(state=None, **kw):
        status.update(kw)
        if state:
            status["state"] = state
        status["progress"] = runner.progress
        status["reached_100"] = runner.reached_100
        status["updated"] = time.time()
        status["elapsed"] = round(status["updated"] - status["started"], 2)
        if a.status:
            try:
                write_json_atomic(a.status, status)
            except Exception:
                pass

    flush("starting")

    hdesk = user32.CreateDesktopW(a.desk, None, None, 0, GENERIC_ALL | DESKTOP_ALL, None)
    if not hdesk:
        runner.log("CreateDesktop failed err=%s" % ctypes.GetLastError())
        flush("finished", stop_mode="error", error="CreateDesktop failed")
        sys.exit(2)

    cmdline = '"' + a.exe + '"'
    for x in a.args:
        if x == "--":
            continue
        cmdline += ' "' + x + '"' if (" " in x or x == "") else " " + x

    si = STARTUPINFOW()
    si.cb = ctypes.sizeof(STARTUPINFOW)
    si.lpDesktop = a.desk
    si.dwFlags = STARTF_USESHOWWINDOW
    si.wShowWindow = SW_HIDE
    pi = PROCESS_INFORMATION()
    cwd = a.cwd or os.path.dirname(a.exe)
    ok = kernel32.CreateProcessW(a.exe, ctypes.create_unicode_buffer(cmdline), None, None, False,
                                 CREATE_UNICODE_ENVIRONMENT, None, cwd, ctypes.byref(si), ctypes.byref(pi))
    if not ok:
        err = ctypes.GetLastError()
        runner.log("CreateProcess failed err=%s" % err)
        flush("finished", stop_mode="error", error="CreateProcess failed err=%s" % err)
        sys.exit(3)
    runner.log("PID %s" % pi.dwProcessId)
    status["target_pid"] = int(pi.dwProcessId)
    flush("running")
    if a.detach:
        print(pi.dwProcessId)
        sys.exit(0)

    t0 = time.time()
    exited = False
    stopped = False
    completion_done = False
    code = None
    stop_mode = None
    evidence = None
    last_activity = time.time()

    def dir_sig(path):
        try:
            items = []
            for e in os.scandir(path):
                try:
                    st = e.stat()
                    items.append((e.name, st.st_size, st.st_mtime_ns))
                except OSError:
                    pass
            items.sort()
            return tuple(items)
        except OSError:
            return None

    sig_dir = a.done_dir if evidence_mode else cwd
    last_sig = dir_sig(sig_dir)
    last_dir_change = time.time()
    seen_100_at = None
    last_status_write = 0.0

    while time.time() - t0 < a.timeout:
        runner.handle_dialogs(hdesk, pi.dwProcessId)
        if runner.stuck_dialog is not None:
            d = runner.stuck_dialog
            runner.log("STOP_DIALOG_STUCK title=%r text=%r clicks=%d" % (d.get("title"), d.get("text"), d.get("clicks", 0)))
            kernel32.TerminateProcess(pi.hProcess, 1)
            kernel32.WaitForSingleObject(pi.hProcess, 1000)
            code = 1
            exited = True
            stop_mode = "dialog_stuck"
            status["error"] = "dialog stuck: %s | %s" % (d.get("title"), d.get("text"))
            break
        w = kernel32.WaitForSingleObject(pi.hProcess, 200)
        if w == 0:
            exited = True
            break
        now = time.time()

        if evidence_mode:
            sig = dir_sig(sig_dir)
            if sig != last_sig:
                last_sig = sig
                last_dir_change = now
            if runner.reached_100:
                if seen_100_at is None:
                    seen_100_at = now
                    runner.log("PROGRESS_100 progress=%d%%" % runner.progress)
                stable_for = now - max(last_dir_change, seen_100_at)
                if stable_for >= a.done_stable:
                    ev_ok, evidence = check_evidence(a.done_dir, done_files, a.done_floor_prefix,
                                                     a.done_since, a.done_min_size)
                    status["evidence"] = evidence
                    status["evidence_ok"] = bool(ev_ok)
                    if ev_ok:
                        runner.log("DONE_EVIDENCE_OK files=%d floors=%s stable=%.1fs" % (
                            len(evidence.get("files") or {}), evidence.get("floor_files_ok"),
                            now - last_dir_change))
                        completion_done = True
                        break
        elif a.stop_on_100 and runner.reached_100:
            sig = dir_sig(cwd)
            if sig != last_sig:
                last_sig = sig
                last_dir_change = now
            if seen_100_at is None:
                seen_100_at = now
                runner.log("PROGRESS_100 progress=%d%%" % runner.progress)
            if now - last_dir_change >= 1.5 and now - seen_100_at >= 1.5:
                runner.log("STOP_ON_100: progress 100%% and cwd idle %.1fs, terminating with rc=0" % (now - last_dir_change))
                kernel32.TerminateProcess(pi.hProcess, 0)
                completion_done = True
                stop_mode = "terminated_on_100"
                code = 0
                stopped = True
                break

        # idle-exit logic: if enabled and no visible windows remain for a while
        if a.idle_exit > 0:
            vis = [h for h in desktop_windows(hdesk) if user32.IsWindowVisible(h)]
            if vis:
                last_activity = time.time()
            elif time.time() - last_activity > a.idle_exit:
                runner.log("idle exit: no visible windows for %.1fs, terminating" % a.idle_exit)
                kernel32.TerminateProcess(pi.hProcess, 0)
                stop_mode = "idle_exit"
                code = 0
                stopped = True
                break

        if now - last_status_write >= 0.25:
            last_status_write = now
            flush("running")

    if completion_done:
        if stop_mode is None:
            # Evidence is complete; ask for normal exit first, then force terminate if needed.
            runner.log("STOPPING_AFTER_DONE graceful attempt")
            if try_graceful_exit(hdesk, pi.dwProcessId, pi, runner, a.graceful_wait):
                stop_mode = "graceful"
                ec = wintypes.DWORD()
                kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(ec))
                code = int(ec.value)
                exited = True
                runner.log("GRACEFUL_EXIT code=%s elapsed=%.1fs" % (code, time.time() - t0))
            else:
                kernel32.TerminateProcess(pi.hProcess, 0)
                wait_rc = kernel32.WaitForSingleObject(pi.hProcess, 3000)
                ec = wintypes.DWORD()
                kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(ec))
                code = int(ec.value)
                stop_mode = "terminated"
                stopped = True
                exited = (wait_rc == 0)
                runner.log("TERMINATED_AFTER_DONE target_exited=%s exit_code=%s elapsed=%.1fs" % (
                    exited, code, time.time() - t0))
    elif exited:
        ec = wintypes.DWORD()
        kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(ec))
        code = int(ec.value)
        if stop_mode != "dialog_stuck":
            stop_mode = "exited"
        runner.log("EXITED code=%s stop_mode=%s elapsed=%.1fs" % (code, stop_mode, time.time() - t0))
        if evidence_mode:
            # Validate evidence even when the process exited on its own.
            ev_ok, evidence = check_evidence(a.done_dir, done_files, a.done_floor_prefix,
                                             a.done_since, a.done_min_size)
            status["evidence"] = evidence
            status["evidence_ok"] = bool(ev_ok)
            if ev_ok:
                completion_done = True
                runner.log("DONE_EVIDENCE_OK (self-exit) files=%d floors=%s" % (
                    len(evidence.get("files") or {}), evidence.get("floor_files_ok")))
    else:
        runner.log("TIMEOUT/TERMINATE elapsed=%.1fs progress=%s%% reached_100=%s" % (
            time.time() - t0, runner.progress, runner.reached_100))
        if try_graceful_exit(hdesk, pi.dwProcessId, pi, runner, min(1.0, a.graceful_wait)):
            ec = wintypes.DWORD()
            kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(ec))
            code = -9
            exited = True
            stop_mode = "timeout_graceful"
        else:
            kernel32.TerminateProcess(pi.hProcess, 9)
            kernel32.WaitForSingleObject(pi.hProcess, 1000)
            ec = wintypes.DWORD()
            kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(ec))
            code = -9
            exited = True
            stop_mode = "timeout"

    target_exited = (kernel32.WaitForSingleObject(pi.hProcess, 0) == 0)
    kernel32.CloseHandle(pi.hThread)
    kernel32.CloseHandle(pi.hProcess)

    flush("finished", stop_mode=stop_mode, target_exited=bool(target_exited),
          exit_code=code, evidence_ok=bool(completion_done and status.get("evidence_ok", False) if evidence_mode else completion_done),
          evidence=status.get("evidence", evidence))
    if evidence_mode:
        sys.exit(0 if completion_done else 1)
    sys.exit(0 if code == 0 else 1)


if __name__ == "__main__":
    main()
