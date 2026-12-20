# -*- coding: utf-8 -*-
"""GSSAP fixed-width GBK text output parser -> structured items / ReportLab flowables.

Handles the typical 广厦 GSSAP text reports (结构信息 / 结构位移 / 周期和地震作用 /
水平力效应验算 / 内外力平衡验算 ...):
  * key: value groups (including two pairs on one line separated by wide blanks)
  * headings
  * fixed-width tables with multi-row (merged) headers, stacked two-row records,
    and trailing "合计: ..." total rows mapped back to their columns
  * per-mode blocks ("振型 N" + table + 合计), optionally dropped via ``drop_modesum``

Public API:
  parse_gssap(txt) -> list of ('h'|'p'|'kv'|'table'|'modesum', ...)
  drop_modesum(items)
  table_flow(tbl, width) / kv_flow(pairs, width) -> ReportLab flowables
  items_to_json(items) -> JSON-serialisable structure
"""
import re

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import Paragraph, Table, TableStyle

from . import report as dc

NUM_RE = re.compile(r"^[<>]?[-+]?\d[\w.,%()+\-/]*$", re.ASCII)
WORD_OK = {"墙", "柱", "梁", "板", "支撑", "满足", "不满足", "是", "否", "框架", "剪力墙", "砌体"}
KV_RE = re.compile(r"^\s*([^:：]{1,60}?)\s*[:：]\s*(.*)$")
DECO_RE = re.compile(r"^\s*[=\-]{5,}\s*$")


def dw(s):
    """display width: CJK/full-width = 2, ASCII = 1."""
    return sum(2 if ord(ch) > 127 else 1 for ch in s)


def toks_dw(line):
    out = []
    for m in re.finditer(r"\S+", line):
        st = dw(line[:m.start()])
        out.append((st, st + dw(m.group()), m.group()))
    return out


def is_val_token(t):
    if NUM_RE.match(t):
        return True
    if t in WORD_OK:
        return True
    if len(t) <= 3 and not any(ch in t for ch in ":：,，。；;"):
        return True
    return False


def is_data(line):
    toks = re.findall(r"\S+", line)
    if len(toks) < 2:
        return False
    if not any(NUM_RE.match(t) for t in toks):
        return False
    return all(is_val_token(t) for t in toks)


def is_heading(s):
    t = s.strip()
    if not t:
        return False
    if "...." in t:
        return True
    if t.endswith(":") or t.endswith("："):
        return True
    if "--" in t:
        return True
    if re.match(r"^\d+[\.、]\s*\S", t) and not is_data(s):
        return True
    return False


def kv_line_pairs(line):
    """split one GSSAP kv line into [(key, val)]; some lines carry two 'key: value' pairs
    separated by wide blanks (e.g. wind-comfort table)."""
    s = line.strip()
    fields = [f for f in re.split(r"\s{2,}", s) if f]
    pairs, key, val = [], None, []
    pending = []

    def _flush():
        if key is not None:
            pairs.append((key, " ".join(val).strip()))

    for f in fields:
        if key is None and not any(ch in f for ch in ":："):
            pending.append(f)
            continue
        if pending:
            f = " ".join(pending) + " " + f
            pending = []
        m = re.match(r"^([^:：]{1,40}?)\s*[:：]\s*(.*)$", f)
        kpart = m.group(1).strip() if m else ""
        is_key = bool(m and kpart and any(ord(ch) > 127 for ch in kpart)
                      and not re.fullmatch(r"[\d\-/.:年月日时分秒\s]+", kpart))
        if is_key:
            _flush()
            key = re.sub(r"\s{2,}", " ", kpart)
            val = [m.group(2).strip()] if m.group(2).strip() else []
        elif key is not None:
            val.append(f)
    _flush()
    if not pairs:
        m = KV_RE.match(line)
        if m:
            pairs = [(re.sub(r"\s{2,}", " ", m.group(1).strip()), m.group(2).strip())]
    return pairs


def clean_heading(s):
    t = s.strip()
    t = re.sub(r"\.{3,}\s*$", "", t).strip()
    t = re.sub(r"\s{2,}", "  ", t)
    return t


def _assign_cols(toks, starts):
    n = len(starts)
    cells = [[] for _ in range(n)]
    for (a, b, txt) in toks:
        best, bi = -1.0, 0
        for k in range(n):
            lo = starts[k]
            hi = starts[k + 1] if k + 1 < n else 10 ** 6
            ov = min(b, hi) - max(a, lo)
            if ov > best:
                best, bi = ov, k
        cells[bi].append((a, txt))
    return [" ".join(t for _, t in sorted(c)).strip() for c in cells]


def build_table(hdr_lines, data_lines):
    """build a table dict {headers, spans, rows, ncols} from header/data raw lines."""
    hdr_toks = [toks_dw(h) for h in hdr_lines]
    starts = sorted(set(t[0] for ts in hdr_toks for t in ts))
    if len(starts) < 2:
        return None
    # stacked (interleaved two-row) table: continuation rows are indented (no first-column value)
    stacked = len(hdr_lines) >= 2 and any(
        (toks_dw(ln) and toks_dw(ln)[0][0] >= 9) for ln in data_lines if ln.strip())
    if stacked:
        s1 = sorted(set(t[0] for t in hdr_toks[0]))
        if len(s1) < 2:
            return None
        ncols = len(s1)
        hrows = [_assign_cols(hdr_toks[r], s1) for r in range(len(hdr_toks))]
        rows = []
        for ln in data_lines:
            ts = toks_dw(ln)
            if not ts:
                continue
            cells = _assign_cols(ts, s1)
            if ts[0][0] >= 9 and rows:
                prev = rows[-1]
                for k in range(ncols):
                    a, b = prev[k], cells[k]
                    if a and b:
                        prev[k] = a if a == b else (a + " / " + b)
                    elif b:
                        prev[k] = b
            else:
                rows.append(cells)
        if not rows:
            return None
        return {"headers": hrows, "spans": [], "rows": rows, "ncols": ncols}
    rows = []
    for ln in data_lines:
        cells = _assign_cols(toks_dw(ln), starts)
        if sum(1 for c in cells if c) < 2:
            return None
        rows.append(cells)
    if not rows:
        return None
    ncols = len(starts)
    nh = len(hdr_lines)
    hrows = [["" for _ in range(ncols)] for _ in range(nh)]
    spans = []
    covered = [[False] * ncols for _ in range(nh)]
    for r, ts in enumerate(hdr_toks):
        for (a, b, txt) in ts:
            best, bi = -1.0, 0
            for k in range(ncols):
                lo = starts[k]
                hi = starts[k + 1] if k + 1 < ncols else 10 ** 6
                ov = min(b, hi) - max(a, lo)
                if ov > best:
                    best, bi = ov, k
            hi_col = bi
            for k in range(bi + 1, ncols):
                lo = starts[k]
                hi = starts[k + 1] if k + 1 < ncols else 10 ** 6
                if min(b, hi) - max(a, lo) > 0:
                    hi_col = k
            hrows[r][bi] = txt
            for k in range(bi, hi_col + 1):
                covered[r][k] = True
            if hi_col > bi:
                spans.append(("SPAN", (bi, r), (hi_col, r)))
    if nh > 1:
        for k in range(ncols):
            if hrows[0][k] and not covered[nh - 1][k]:
                spans.append(("SPAN", (k, 0), (k, nh - 1)))
    return {"headers": hrows, "spans": spans, "rows": rows, "ncols": ncols}


def _pstyle(font, fs, align=TA_CENTER):
    return ParagraphStyle("g", fontName=font, fontSize=fs, leading=fs * 1.32, alignment=align, wordWrap="CJK")


def table_flow(tbl, width=476.2, fs_max=7.6):
    """render parsed table as a full-width bordered table with gray header."""
    ncols = tbl["ncols"]
    hrows, rows, spans = tbl["headers"], tbl["rows"], tbl["spans"]
    nh = len(hrows)

    def natural(fs):
        ws = [0.0] * ncols
        for r in range(nh):
            for k in range(ncols):
                t = hrows[r][k]
                if t:
                    ws[k] = max(ws[k], dc.pdfmetrics.stringWidth(t, dc.HEI, fs) + 7.0)
        for row in rows:
            for k, c in enumerate(row):
                ws[k] = max(ws[k], dc.pdfmetrics.stringWidth(c, dc.SONG, fs) + 7.0)
        return ws

    fs = fs_max
    ws = natural(fs)
    while sum(ws) > width and fs > 5.6:
        fs -= 0.2
        ws = natural(fs)
    tot = sum(ws) or 1.0
    ws = [w * width / tot for w in ws]
    align_cols = []
    for k in range(ncols):
        longcnt = sum(1 for row in rows if len(row[k]) > 6)
        align_cols.append(TA_LEFT if longcnt > len(rows) * 0.5 else TA_CENTER)
    cs = [_pstyle(dc.SONG, fs, a) for a in align_cols]
    hs = _pstyle(dc.HEI, fs, TA_CENTER)
    data = []
    for r in range(nh):
        data.append([Paragraph(hrows[r][k], hs) if hrows[r][k] else "" for k in range(ncols)])
    for row in rows:
        data.append([Paragraph(row[k], cs[k]) for k in range(ncols)])
    t = Table(data, colWidths=ws, repeatRows=nh, hAlign="LEFT")
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("LEFTPADDING", (0, 0), (-1, -1), 2.2), ("RIGHTPADDING", (0, 0), (-1, -1), 2.2),
          ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
          ("BACKGROUND", (0, 0), (-1, nh - 1), colors.HexColor("#e8e8e8"))]
    st += spans
    t.setStyle(TableStyle(st))
    return t


def kv_flow(pairs, width=476.2, fs=7.5):
    """key-value pairs rendered as a 4-column 项目/取值 table."""
    rows = [["项目", "取值", "项目", "取值"]]
    for i in range(0, len(pairs), 2):
        a = pairs[i]
        b = pairs[i + 1] if i + 1 < len(pairs) else None
        rows.append([a[0], a[1] if a[1] else "—", b[0] if b else "", (b[1] if b[1] else "—") if b else ""])
    cs = _pstyle(dc.SONG, fs, TA_LEFT)
    cc = _pstyle(dc.SONG, fs, TA_CENTER)
    hs = _pstyle(dc.HEI, fs, TA_CENTER)
    data = [[Paragraph(c, hs) for c in rows[0]]]
    for r in rows[1:]:
        data.append([Paragraph(r[0], cc), Paragraph(r[1], cs), Paragraph(r[2], cc), Paragraph(r[3], cs)])
    ws = [width * 0.235, width * 0.265, width * 0.235, width * 0.265]
    t = Table(data, colWidths=ws, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#555555")),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
                           ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e8e8"))]))
    return t


NAN_RE = re.compile(r"(?<![A-Za-z0-9_])-?nan(?:\(ind\))?(?![A-Za-z0-9_])", re.I)


def clean_nan(txt):
    """replace numeric failure tokens (nan / -nan(ind) / -nan) with an em dash placeholder."""
    return NAN_RE.sub("—", txt)


def parse_gssap(txt):
    """return list of items: ('h', text) ('p', text) ('kv', pairs) ('table', tbl) ('modesum', mode, vals, dir)."""
    txt = clean_nan(txt or "")
    lines = txt.splitlines()
    items = []
    i, n = 0, len(lines)
    cur_dir = ""
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s or DECO_RE.match(line):
            i += 1
            continue
        # modal force block: "振型 N" + header + rows + 合计
        m = re.match(r"^振型\s+(\d+)$", s)
        if m:
            k = i + 1
            while k < n and not lines[k].strip():
                k += 1
            if k + 1 < n and not is_data(lines[k]) and is_data(lines[k + 1]):
                kk = k + 1
                while kk < n and is_data(lines[kk]):
                    kk += 1
                total = None
                t = kk
                while t < n and (not lines[t].strip() or DECO_RE.match(lines[t]) or lines[t].strip().startswith("---")):
                    t += 1
                if t < n and lines[t].strip().startswith("合计"):
                    tv = re.findall(r"[-+]?\d[\d.]*", lines[t])
                    if len(tv) >= 3:
                        total = tv[-3:]
                if total:
                    items.append(("modesum", int(m.group(1)), total, cur_dir))
                    i = kk
                    while i < n:
                        t_ = lines[i].strip()
                        if not t_ or t_.startswith("---") or t_.startswith("合计"):
                            i += 1
                        else:
                            break
                    continue
        # kv group (before heading, so "项目名称:" empty-value items stay kv; "目录:" stays heading)
        mk = KV_RE.match(line)
        if mk and not is_data(line) and not s.startswith("目录"):
            pairs = []
            j = i
            while j < n:
                sj = lines[j]
                if not sj.strip():
                    break
                mj = KV_RE.match(sj)
                if not mj or is_data(sj) or sj.strip().startswith("目录"):
                    break
                pairs.extend(kv_line_pairs(sj))
                j += 1
            if pairs:
                items.append(("kv", pairs))
                i = j
                continue
        if is_heading(s):
            h = clean_heading(s)
            if "地震方向" in h:
                cur_dir = h
            items.append(("h", h))
            i += 1
            continue
        if "=" in s and not is_data(line):
            me = re.match(r"^\s*([^=：:]{2,40}?)\s*=\s*(.+)$", line)
            if me:
                pairs = []
                j = i
                while j < n:
                    mj = re.match(r"^\s*([^=：:]{2,40}?)\s*=\s*(.+)$", lines[j])
                    if not mj:
                        break
                    pairs.append((mj.group(1).strip(), mj.group(2).strip()))
                    j += 1
                if pairs:
                    items.append(("kv", pairs))
                    i = j
                    continue
            items.append(("p", re.sub(r"\s{2,}", "  ", s)))
            i += 1
            continue
        # table block
        j = i
        hdr = []
        while j < n and len(hdr) < 3:
            sj = lines[j].strip()
            if not sj or DECO_RE.match(lines[j]):
                break
            if is_data(lines[j]) or is_heading(sj) or "=" in sj or (KV_RE.match(lines[j]) and not is_data(lines[j])):
                break
            hdr.append(lines[j])
            j += 1
        if hdr and j < n and is_data(lines[j]):
            k = j
            drows = []
            while k < n and is_data(lines[k]):
                drows.append(lines[k])
                k += 1
            tbl = build_table(hdr, drows)
            if tbl:
                # trailing "合计: ..." line -> append as total row, tokens mapped by display columns
                t = k
                while t < n and (not lines[t].strip() or DECO_RE.match(lines[t])):
                    t += 1
                if t < n and lines[t].strip().startswith("合计"):
                    hdr_toks = [toks_dw(h) for h in hdr]
                    starts = sorted(set(tk[0] for ts in hdr_toks for tk in ts))
                    if len(starts) == tbl["ncols"]:
                        vals = [tk for tk in toks_dw(lines[t]) if not tk[2].startswith("合计")]
                        cols = [""] * tbl["ncols"]
                        for (a, b, txt) in vals:
                            best, bi = -1, 0
                            for ci in range(len(starts)):
                                lo = starts[ci]
                                hi = starts[ci + 1] if ci + 1 < len(starts) else 10 ** 6
                                ov = min(b, hi) - max(a, lo)
                                if ov > best:
                                    best, bi = ov, ci
                            cols[bi] = (cols[bi] + " " + txt).strip()
                        if any(c for c in cols[1:]):
                            cols[0] = "合计"
                            tbl["rows"].append(cols)
                            k = t + 1
                items.append(("table", tbl))
                i = k
                continue
        items.append(("p", re.sub(r"\s{2,}", "  ", s)))
        i += 1
    return items


def drop_modesum(items):
    """modal blocks are summarised by GSSAP's own '各振型作用下...' table; drop per-mode sums."""
    return [it for it in items if it[0] != "modesum"]


def items_to_json(items):
    """JSON-serialisable view of parsed items."""
    out = []
    for it in items:
        kind = it[0]
        if kind in ("h", "p"):
            out.append({"type": kind, "text": it[1]})
        elif kind == "kv":
            out.append({"type": "kv", "pairs": [[k, v] for k, v in it[1]]})
        elif kind == "table":
            tbl = it[1]
            out.append({"type": "table", "ncols": tbl["ncols"], "headers": tbl["headers"],
                        "rows": tbl["rows"], "spans": [[list(a), list(b)] for a, b in tbl["spans"]]})
        elif kind == "modesum":
            out.append({"type": "modesum", "mode": it[1], "values": it[2], "direction": it[3]})
    return out
