# -*- coding: utf-8 -*-
"""Structural model IR -> GSCAD project via GsGen.exe (GsData64.dll).

Usage:
    from model import Model
    m = Model(r"C:\\GSCAD\\PRJ\\T_GEN1\\Gen1")
    m.worknames(); m.layers(heights=[3.0,3.0])
    ...
    m.write(1); m.write(2); m.done()
    res = m.run()          # -> dict(ok, log, lines)
"""
import os
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GSGEN = os.environ.get("STRUCTCAD_GSGEN", os.path.join(HERE, "gsgen", "bin", "GsGen.exe"))


def _f(v):
    return "%.6g" % v


# GsGen / GSSAP crash or reject the model outright for these inputs; fail fast in Python.
MAX_SLAB_VERTS = 12
MIN_SLAB_SPAN = 2.0  # metres; spans <= 2.0 m make GSSAP stop with nFreeDOF=0


def rc_note(rc):
    """human-readable note for a Windows process return code / NTSTATUS ('' when rc == 0)."""
    try:
        rc = int(rc) & 0xFFFFFFFF
    except (TypeError, ValueError):
        return ""
    if rc == 0:
        return ""
    notes = {
        0xC0000005: "ACCESS_VIOLATION 内存访问违例（常见于路径/模型数据异常或 GSCAD 版本不匹配）",
        0xC00000FD: "STACK_OVERFLOW 栈溢出（模型规模或递归异常）",
        0xC0000374: "HEAP CORRUPTION 堆损坏（常见于 GsGen/GSCAD 动态库版本冲突或并发调用）",
        0xC0000409: "STACK_BUFFER_OVERRUN / GSP 快速失败（常见于 GSSAP 内部校验失败，如板跨过小、网格异常）",
        0xC0000135: "DLL_NOT_FOUND 缺少依赖 DLL",
        0xC0000142: "DLL_INIT_FAILED 动态库初始化失败",
        0x80000003: "BREAKPOINT 断点/断言失败",
    }
    desc = notes.get(rc)
    if not desc:
        desc = "未知返回码"
        if rc & 0x80000000:
            desc += "（异常/崩溃退出）"
    return "rc=0x%08X %s" % (rc, desc)


class Model:
    def __init__(self, prj_noext):
        """prj_noext: full path WITHOUT .prj, e.g. C:\\GSCAD\\PRJ\\T_GEN1\\Gen1"""
        self.prj = prj_noext
        self.lines = []
        self.cur_top = 0.0  # top elevation of the current floor being emitted

    def cmd(self, *tokens):
        self.lines.append(" ".join(str(t) for t in tokens))

    # ---------- global setup ----------
    def init(self):
        self.cmd("INIT", self.prj)

    def worknames(self):
        self.cmd("WORKNAMES")

    def set_general(self, block, **kw):
        """block in GEN/QUAKE/WIND/MOD/MAT/BASE/BRICK; kw -> field=value"""
        toks = ["SET", block]
        for k, v in kw.items():
            if isinstance(v, (list, tuple)):
                v = ",".join(_f(x) for x in v)
            elif isinstance(v, float):
                v = _f(v)
            toks.append("%s=%s" % (k, v))
        self.cmd(*toks)

    def get_general(self, block):
        self.cmd("GET", block)

    def layers(self, heights, bounds=None, col_cls=20, beam_cls=20, slab_cls=20,
               mortar=5.0, brick=7.5, tower=None):
        """heights: per natural floor; bounds: cumulative natural floor count per std layer
        (default: every floor its own std layer)."""
        nf = len(heights)
        if bounds is None:
            bounds = list(range(1, nf + 1))

        def rep(v, n):
            return [v] * n if not isinstance(v, (list, tuple)) else list(v)

        cc = rep(col_cls, nf)
        bc = rep(beam_cls, nf)
        sc = rep(slab_cls, nf)
        mo = rep(mortar, nf)
        br = rep(brick, nf)
        tw = rep(1 if tower is None else tower, nf)
        self.cmd("LAYERS", nf,
                 ",".join(_f(x) for x in heights),
                 ",".join(str(x) for x in bounds),
                 ",".join(str(x) for x in cc),
                 ",".join(str(x) for x in bc),
                 ",".join(str(x) for x in sc),
                 ",".join(_f(x) for x in mo),
                 ",".join(_f(x) for x in br),
                 ",".join(str(x) for x in tw))

    # ---------- elements (z given relative to current floor top) ----------
    def axis(self, x1, y1, x2, y2):
        self.cmd("AXIS", _f(x1), _f(y1), _f(x2), _f(y2))

    def _colbeam(self, kind, x1, y1, z1, x2, y2, z2, angle, sect, B, H, mat, gx, gy,
                 conc=None, main=None, hoop=None, prot=None):
        toks = [kind, _f(x1), _f(y1), _f(z1), _f(x2), _f(y2), _f(z2),
                _f(angle), int(sect), _f(B), _f(H), 0, 0, 0, 0, 0, 0, 0, int(gx), int(gy), int(mat)]
        if conc is not None:
            toks += [_f(conc), _f(main if main is not None else 360), _f(hoop if hoop is not None else 270),
                     _f(prot if prot is not None else 30)]
        self.cmd(*toks)

    def col(self, x, y, z_bot, z_top, B=0.4, H=0.4, angle=0.0, sect=1, mat=6, gx=0, gy=0,
            conc=30, main=360, hoop=270, prot=0.03):
        """column from (x,y,z_bot) to (x,y,z_top) in floor-relative z"""
        self._colbeam("COL", x, y, z_bot, x, y, z_top, angle, sect, B, H, mat, gx, gy, conc, main, hoop, prot)

    def beam(self, x1, y1, z1, x2, y2, z2, B=0.3, H=0.6, angle=0.0, sect=1, mat=6, gx=0, gy=0,
             conc=30, main=360, hoop=270, prot=0.03):
        self._colbeam("BEAM", x1, y1, z1, x2, y2, z2, angle, sect, B, H, mat, gx, gy, conc, main, hoop, prot)

    def wall(self, x1, y1, z_bot, x2, y2, z_top, T=0.2, mat=6):
        """vertical wall from (x1,y1,z_bot) to (x2,y2,z_top)"""
        self.cmd("WALL", _f(x1), _f(y1), _f(z_bot), _f(x2), _f(y2), _f(z_top), _f(T), int(mat))

    def slab(self, pts, T=0.12, loads=None):
        """pts: [(x,y,z)...] polygon corners in floor-relative z; loads: {case: q} e.g. {1:1.5, 2:2.0}"""
        n = len(pts)
        if n < 3:
            raise ValueError("slab needs at least 3 vertices, got %d" % n)
        if n > MAX_SLAB_VERTS:
            raise ValueError("slab polygon has %d vertices; GSSAP supports at most %d" % (n, MAX_SLAB_VERTS))
        xs = [float(p[0]) for p in pts]
        ys = [float(p[1]) for p in pts]
        sx, sy = max(xs) - min(xs), max(ys) - min(ys)
        if min(sx, sy) <= MIN_SLAB_SPAN:
            raise ValueError("slab span %.2f x %.2f m is <= %.1f m; GSSAP stops with nFreeDOF=0 "
                             "(slab too small)" % (sx, sy, MIN_SLAB_SPAN))
        toks = ["SLAB", n, _f(T)]
        if loads:
            toks.append("loads=" + ";".join("%d:%s" % (int(k), _f(v)) for k, v in loads.items()))
        toks += [_f(p[0]) for p in pts] + [_f(p[1]) for p in pts] + [_f(p[2]) for p in pts]
        self.cmd(*toks)

    def write(self, std_no, prec=-1.0):
        self.cmd("WRITE", int(std_no), _f(prec))

    def deleteall(self):
        self.cmd("DELETEALL")

    def done(self):
        self.cmd("DONE")

    def quit(self):
        self.cmd("QUIT")

    # ---------- execute ----------
    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="gbk", errors="replace") as f:
            f.write("\n".join(self.lines) + "\n")

    def run(self, timeout=180, tag=None, workdir=None):
        pdir = os.path.dirname(self.prj)
        os.makedirs(pdir, exist_ok=True)
        tag = tag or time.strftime("%H%M%S")
        cmdfile = os.path.join(pdir, "gsgen_%s.cmd" % tag)
        self.save(cmdfile)
        r = subprocess.run([GSGEN, cmdfile], capture_output=True, timeout=timeout, cwd=workdir or os.path.dirname(GSGEN))
        out = r.stdout.decode("utf-8", "replace")
        err = r.stderr.decode("utf-8", "replace")
        lines = out.splitlines()
        fails = [l for l in lines if l.startswith("ERR") or l.startswith("WARN")]
        zeros = [l for l in lines if l.startswith("OK ") and l.endswith(" 0")]
        return {"ok": r.returncode == 0 and not fails, "rc": r.returncode, "log": cmdfile,
                "stdout": out, "stderr": err, "fails": fails, "zeros": zeros[:20]}
