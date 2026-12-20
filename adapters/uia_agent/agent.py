# -*- coding: utf-8 -*-
"""Elevated Windows UI automation agent (HTTP on 127.0.0.1:8765).

Run elevated (``ensure_agent.ps1`` registers a scheduled task with RunLevel=Highest) so it
can operate high-integrity windows such as GSCAD / GSSAP / Revit dialogs that a normal
process cannot reach because of Windows UIPI.

Protocol
  GET  /ping            -> {"ok": true, "pid": ...}
  POST /cmd  {json op}  -> {"ok": true, "result": ...}  or  {"ok": false, "error": ..., "trace": ...}

Ops: ping, windows, screenshot, click, move, drag, scroll, key, type, paste,
     clipboard_set, clipboard_get, focus, move_window, close, win_show, run, spawn,
     kill, procs, sleep.

Environment:
  STRUCTCAD_SHOTS        directory for screenshots (default ~/.structcad/shots)
  STRUCTCAD_UIA_PORT     listen port (default 8765; also accepted as argv[1])
Requires: Pillow (for screenshots), Windows.
"""
import base64
import ctypes
import io
import json
import os
import subprocess
import sys
import time
import traceback
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SHOTS = os.environ.get("STRUCTCAD_SHOTS") or os.path.join(os.path.expanduser("~"), ".structcad", "shots")
os.makedirs(SHOTS, exist_ok=True)

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
gdi32 = ctypes.windll.gdi32
try:
    user32.SetProcessDPIAware()
except Exception:
    pass

from PIL import ImageGrab, Image  # noqa: E402


def grab_printwindow(hwnd, flags=2):
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    hdc = user32.GetWindowDC(hwnd)
    mfc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mfc, bmp)
    ok = user32.PrintWindow(hwnd, mfc, flags)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                    ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                    ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                    ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                    ("biClrImportant", wintypes.DWORD)]

    bi = BITMAPINFOHEADER()
    bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bi.biWidth = w
    bi.biHeight = -h
    bi.biPlanes = 1
    bi.biBitCount = 32
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mfc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mfc)
    user32.ReleaseDC(hwnd, hdc)
    return ok, img


# ---------------- SendInput definitions ----------------
ULONG_PTR = ctypes.c_size_t
INPUT_MOUSE = 0
INPUT_KEYBOARD = 1


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG),
                ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", ULONG_PTR)]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD), ("wParamH", wintypes.WORD)]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]


def _send(inp):
    n = user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
    if n != 1:
        err = kernel32.GetLastError()
        raise RuntimeError(f"SendInput failed err={err}")


def _mouse(flags, dx=0, dy=0, data=0):
    inp = INPUT(type=INPUT_MOUSE)
    inp.u.mi = MOUSEINPUT(dx, dy, data, flags, 0, 0)
    _send(inp)


def _key(vk=0, scan=0, flags=0):
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.u.ki = KEYBDINPUT(vk, scan, flags, 0, 0)
    _send(inp)


VK = {
    "ctrl": 0x11, "shift": 0x10, "alt": 0x12, "win": 0x5B, "enter": 0x0D, "return": 0x0D,
    "esc": 0x1B, "escape": 0x1B, "tab": 0x09, "space": 0x20, "backspace": 0x08, "del": 0x2E,
    "delete": 0x2E, "insert": 0x2D, "home": 0x24, "end": 0x23, "pgup": 0x21, "pgdn": 0x22,
    "left": 0x25, "up": 0x26, "right": 0x27, "down": 0x28, "capslock": 0x14,
    "numlock": 0x90, "scrolllock": 0x91, "printscreen": 0x2C, "pause": 0x13, "apps": 0x5D,
    "add": 0x6B, "subtract": 0x6D, "multiply": 0x6A, "divide": 0x6F, "decimal": 0x6E,
}
for i in range(1, 25):
    VK[f"f{i}"] = 0x6F + i
for c in "0123456789":
    VK[c] = ord(c)
for c in "abcdefghijklmnopqrstuvwxyz":
    VK[c] = ord(c.upper())
VK.update({";": 0xBA, "=": 0xBB, ",": 0xBC, "-": 0xBD, ".": 0xBE, "/": 0xBF, "`": 0xC0,
           "[": 0xDB, "\\": 0xDC, "]": 0xDD, "'": 0xDE})


def move_to(x, y):
    user32.SetCursorPos(int(x), int(y))
    time.sleep(0.02)


def mouse_button(button="left", down=True):
    flags = {"left": (0x0002, 0x0004), "right": (0x0008, 0x0010), "middle": (0x0020, 0x0040)}[button]
    _mouse(flags[0] if down else flags[1])


def click(x, y, button="left", count=1, interval=0.06):
    move_to(x, y)
    for i in range(count):
        mouse_button(button, True)
        time.sleep(0.02)
        mouse_button(button, False)
        if i < count - 1:
            time.sleep(interval)
    time.sleep(0.05)


def drag(x1, y1, x2, y2, button="left", duration=0.5, steps=20):
    move_to(x1, y1)
    mouse_button(button, True)
    time.sleep(0.05)
    for i in range(1, steps + 1):
        t = i / steps
        move_to(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)
        time.sleep(duration / steps)
    time.sleep(0.05)
    mouse_button(button, False)


def scroll(x, y, delta):
    move_to(x, y)
    d = int(delta * 120)
    while d != 0:
        step = max(-120, min(120, d))
        _mouse(0x0800, 0, 0, step & 0xFFFFFFFF)
        d -= step
        time.sleep(0.03)


def press_key(combo):
    parts = [p.strip().lower() for p in combo.split("+") if p.strip()]
    if not parts:
        return
    vks = []
    for p in parts:
        if p not in VK:
            raise ValueError(f"unknown key: {p}")
        vks.append(VK[p])
    for vk in vks:
        _key(vk=vk, scan=0, flags=0)
        time.sleep(0.015)
    for vk in reversed(vks):
        _key(vk=vk, scan=0, flags=0x0002)
        time.sleep(0.015)


def type_unicode(text, delay=0.0):
    for ch in text:
        if ch == "\n":
            _key(vk=0x0D, scan=0, flags=0)
            _key(vk=0x0D, scan=0, flags=0x0002)
        elif ch == "\t":
            _key(vk=0x09, scan=0, flags=0)
            _key(vk=0x09, scan=0, flags=0x0002)
        else:
            b = ch.encode("utf-16-le")
            for i in range(0, len(b), 2):
                scan = int.from_bytes(b[i:i + 2], "little")
                _key(vk=0, scan=scan, flags=0x0004)
                _key(vk=0, scan=scan, flags=0x0004 | 0x0002)
        if delay:
            time.sleep(delay)


def clipboard_set(text):
    p = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command",
                        "$t=[Console]::In.ReadToEnd(); Set-Clipboard -Value $t"],
                       input=text.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError("clipboard set failed: " + p.stderr.decode("utf-8", "ignore"))


def clipboard_get():
    p = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", "Get-Clipboard -Raw"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.stdout.decode("utf-8", "ignore")


def paste_text(text):
    clipboard_set(text)
    time.sleep(0.08)
    press_key("ctrl+v")
    time.sleep(0.08)


# ---------------- window enumeration ----------------
def enum_windows(visible_only=True):
    res = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        if visible_only and not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value
        cls = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, cls, 256)
        r = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(r))
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        res.append({"hwnd": int(hwnd), "pid": int(pid.value), "title": title, "class": cls.value,
                    "rect": [r.left, r.top, r.right, r.bottom],
                    "min": bool(user32.IsIconic(hwnd)), "max": bool(user32.IsZoomed(hwnd))})
        return True

    user32.EnumWindows(cb, 0)
    return res


def find_window(title_sub, cls=None, pid=None):
    cands = []
    for w in enum_windows(True):
        if title_sub is not None and title_sub.lower() not in w["title"].lower():
            continue
        if cls is not None and cls.lower() != w["class"].lower():
            continue
        if pid is not None and pid != w["pid"]:
            continue
        cands.append(w)
    if not cands:
        return None
    cands.sort(key=lambda w: (w["rect"][2] - w["rect"][0]) * (w["rect"][3] - w["rect"][1]), reverse=True)
    return cands[0]


def get_window_rect(w):
    r = wintypes.RECT()
    user32.GetWindowRect(w["hwnd"], ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom


def screenshot(path, window=None, hwnd=None, all_screens=False):
    if hwnd is not None:
        w = next((x for x in enum_windows(False) if x["hwnd"] == int(hwnd)), None)
        if w is None:
            raise RuntimeError("hwnd not found")
    elif window is not None:
        w = find_window(window)
        if w is None:
            raise RuntimeError(f"window not found: {window}")
    else:
        w = None
    if w is not None:
        l, t, r, b = get_window_rect(w)
        vx = user32.GetSystemMetrics(76)
        vy = user32.GetSystemMetrics(77)
        vw = user32.GetSystemMetrics(78)
        vh = user32.GetSystemMetrics(79)
        l = max(l, vx); t = max(t, vy); r = min(r, vx + vw); b = min(b, vy + vh)
        img = ImageGrab.grab(bbox=(l, t, r, b), all_screens=True)
    else:
        img = ImageGrab.grab(all_screens=True)
        vx = user32.GetSystemMetrics(76); vy = user32.GetSystemMetrics(77)
        l, t = vx, vy
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img.save(path)
    return {"path": path, "size": img.size, "origin": [l, t]}


def focus_window(hwnd=None, title=None, cls=None, pid=None, maximize=False, restore=False):
    if hwnd is None:
        w = find_window(title, cls=cls, pid=pid)
        if w is None:
            raise RuntimeError(f"window not found: {title}")
        hwnd = w["hwnd"]
    hwnd = int(hwnd)
    if restore or maximize:
        user32.ShowWindow(hwnd, 9 if restore else 3)
    _key(vk=0x12, scan=0, flags=0); _key(vk=0x12, scan=0, flags=0x0002)
    user32.ShowWindow(hwnd, 5)
    ok = user32.SetForegroundWindow(hwnd)
    time.sleep(0.15)
    fg = user32.GetForegroundWindow()
    return {"hwnd": hwnd, "set_ok": bool(ok), "foreground": int(fg), "is_fg": int(fg) == hwnd}


def window_state(hwnd):
    for w in enum_windows(False):
        if w["hwnd"] == int(hwnd):
            return w
    return None


def move_window(hwnd, x, y, w=None, h=None):
    SWP_NOSIZE = 0x0001
    SWP_NOZORDER = 0x0004
    flags = SWP_NOZORDER
    if w is None or h is None:
        flags |= SWP_NOSIZE
        user32.SetWindowPos(int(hwnd), 0, int(x), int(y), 0, 0, flags)
    else:
        user32.SetWindowPos(int(hwnd), 0, int(x), int(y), int(w), int(h), flags)
    return window_state(hwnd)


def close_window(hwnd):
    return bool(user32.PostMessageW(int(hwnd), 0x0010, 0, 0))


def handle(cmd):
    op = cmd.get("op")
    if op == "ping":
        return {"ok": True, "elevated": bool(user32.IsUserAnAdmin()) if hasattr(user32, "IsUserAnAdmin") else None,
                "pid": os.getpid()}
    if op == "windows":
        return {"windows": enum_windows(True)}
    if op == "screenshot":
        name = cmd.get("name", "shot")
        path = os.path.join(SHOTS, name + ".png")
        if cmd.get("method") == "printwindow":
            hwnd = cmd.get("hwnd")
            if hwnd is None:
                w = find_window(cmd.get("window"), pid=cmd.get("pid"))
                if w is None:
                    raise RuntimeError("window not found")
                hwnd = w["hwnd"]
            ok, img = grab_printwindow(int(hwnd), int(cmd.get("flags", 2)))
            img.save(path)
            return {"path": path, "size": img.size, "printwindow_ok": bool(ok)}
        return screenshot(path, window=cmd.get("window"), hwnd=cmd.get("hwnd"), all_screens=cmd.get("all", False))
    if op == "click":
        click(cmd["x"], cmd["y"], cmd.get("button", "left"), cmd.get("count", 1), cmd.get("interval", 0.06))
        return {"ok": True}
    if op == "move":
        move_to(cmd["x"], cmd["y"])
        return {"ok": True}
    if op == "drag":
        drag(cmd["x1"], cmd["y1"], cmd["x2"], cmd["y2"], cmd.get("button", "left"), cmd.get("duration", 0.5))
        return {"ok": True}
    if op == "scroll":
        scroll(cmd["x"], cmd["y"], cmd.get("delta", 1))
        return {"ok": True}
    if op == "key":
        press_key(cmd["combo"])
        return {"ok": True}
    if op == "type":
        type_unicode(cmd["text"], cmd.get("delay", 0.0))
        return {"ok": True}
    if op == "paste":
        paste_text(cmd["text"])
        return {"ok": True}
    if op == "clipboard_set":
        clipboard_set(cmd["text"])
        return {"ok": True}
    if op == "clipboard_get":
        return {"text": clipboard_get()}
    if op == "focus":
        return focus_window(hwnd=cmd.get("hwnd"), title=cmd.get("title"), cls=cmd.get("cls"), pid=cmd.get("pid"),
                            maximize=cmd.get("maximize", False), restore=cmd.get("restore", False))
    if op == "move_window":
        return {"state": move_window(cmd["hwnd"], cmd["x"], cmd["y"], cmd.get("w"), cmd.get("h"))}
    if op == "close":
        return {"ok": close_window(cmd["hwnd"])}
    if op == "win_show":
        states = {"hide": 0, "show": 5, "min": 6, "restore": 9, "max": 3}
        hwnd = cmd.get("hwnd")
        if hwnd is None:
            w = find_window(cmd.get("title"), pid=cmd.get("pid"))
            if w is None:
                raise RuntimeError("window not found")
            hwnd = w["hwnd"]
        user32.ShowWindow(int(hwnd), states[cmd.get("state", "restore")])
        time.sleep(0.2)
        return {"ok": True}
    if op == "run":
        cwd = cmd.get("cwd") or os.getcwd()
        timeout = cmd.get("timeout", 120)
        shell = cmd.get("shell", True)
        creation = 0x08000000  # CREATE_NO_WINDOW
        p = subprocess.Popen(cmd["command"], cwd=cwd, shell=shell, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             creationflags=creation)
        try:
            out, err = p.communicate(timeout=timeout)
            return {"returncode": p.returncode, "stdout": out.decode("utf-8", "replace"),
                    "stderr": err.decode("utf-8", "replace")}
        except subprocess.TimeoutExpired:
            p.kill()
            return {"returncode": -1, "timeout": True}
    if op == "spawn":
        exe = cmd["exe"]
        args = cmd.get("args", [])
        cwd = cmd.get("cwd") or os.getcwd()
        DETACHED_PROCESS = 0x00000008
        CREATE_NEW_PROCESS_GROUP = 0x00000200
        p = subprocess.Popen([exe] + args, cwd=cwd, close_fds=True,
                             creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP)
        time.sleep(cmd.get("wait", 0.5))
        return {"pid": p.pid, "alive": p.poll() is None}
    if op == "kill":
        p = subprocess.run(["taskkill", "/PID", str(int(cmd["pid"])), "/F"], capture_output=True)
        return {"ok": p.returncode == 0, "out": p.stdout.decode("gbk", "replace") + p.stderr.decode("gbk", "replace")}
    if op == "procs":
        p = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json -Compress"],
                           capture_output=True)
        return {"procs": json.loads(p.stdout.decode("utf-8", "replace") or "[]")}
    if op == "sleep":
        time.sleep(cmd.get("sec", 0.5))
        return {"ok": True}
    raise ValueError(f"unknown op {op}")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _reply(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/ping":
            self._reply({"ok": True, "pid": os.getpid()})
        else:
            self._reply({"error": "use POST /cmd"}, 404)

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            cmd = json.loads(self.rfile.read(n).decode("utf-8"))
            res = handle(cmd)
            self._reply({"ok": True, "result": res})
        except Exception as e:
            self._reply({"ok": False, "error": str(e), "trace": traceback.format_exc()}, 500)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("STRUCTCAD_UIA_PORT", "8765"))
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("agent listening", port, flush=True)
    srv.serve_forever()
