# -*- coding: utf-8 -*-
"""Client for the elevated UI agent. Usage:
  python ui.py <op> [k=v ...]
or import: from ui import ui; ui("click", x=1, y=2)
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

AGENT = os.environ.get("STRUCTCAD_UIA_URL", "http://127.0.0.1:8765").rstrip("/")


def ui(op, **kw):
    kw["op"] = op
    req = urllib.request.Request(AGENT + "/cmd", data=json.dumps(kw).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError(f"agent error: {e}")
    if not res.get("ok"):
        raise RuntimeError(res.get("error") + "\n" + res.get("trace", ""))
    return res["result"]


def ensure_agent():
    """Start the elevated agent via UAC prompt if it is not already running."""
    try:
        with urllib.request.urlopen(AGENT + "/ping", timeout=2) as r:
            return json.loads(r.read().decode())
    except Exception:
        pass
    py = os.environ.get("STRUCTCAD_PYTHON") or sys.executable
    agent = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent.py")
    ps = f"Start-Process -FilePath '{py}' -ArgumentList '{agent}' -Verb RunAs -WindowStyle Hidden"
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    for _ in range(40):
        time.sleep(0.25)
        try:
            with urllib.request.urlopen(AGENT + "/ping", timeout=2) as r:
                return json.loads(r.read().decode())
        except Exception:
            continue
    raise RuntimeError("agent failed to start")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    op = sys.argv[1]
    kw = {}
    for a in sys.argv[2:]:
        if "=" in a:
            k, v = a.split("=", 1)
            try:
                v = json.loads(v)
            except Exception:
                pass
            kw[k] = v
    print(json.dumps(ui(op, **kw), ensure_ascii=False, indent=1))
