# -*- coding: utf-8 -*-
"""Parse GSSAP text outputs into structured metrics JSON.

Usage:
    from results import collect_metrics
    metrics = collect_metrics(r"C:\\GSCAD\\PRJ\\T_FRAME7\\Frame.prj")
CLI:
    python results.py <prj> [out.json]
"""
import glob
import json
import os
import re
import sys
import time


def _read_gbk(path):
    with open(path, "rb") as f:
        return f.read().decode("gbk", "replace")


def _norm_dir(s):
    s = str(s).strip()
    try:
        v = float(s)
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
    except Exception:
        pass
    return s


def _to_float(s):
    try:
        return float(s)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 结构信息
# ---------------------------------------------------------------------------
def parse_floors_info(txt):
    out = {}
    m = re.search(r"结构总层数\s*[:：]\s*(\d+)", txt)
    if m:
        out["total_floors"] = int(m.group(1))
    for key, label in (("basement_floors", "地下室层数"), ("structural_type", "结构形式"),
                       ("material_type", "结构材料信息"), ("seismic_intensity", "地震设防烈度"),
                       ("design_group", "地震设计分组"), ("characteristic_period", "特征周期"),
                       ("alpha_max", "水平地震影响系数最大值"), ("period_reduction_factor", "周期折减系数"),
                       ("seismic_directions", "地震作用方向"), ("wind_directions", "风作用方向"),
                       ("basic_wind_pressure", "计算风荷的基本风压"), ("roughness", "地面粗糙度"),
                       ("shape_coefficient", "第1段体形系数"), ("mode_count", "振型数")):
        mm = re.search(r"^\s*" + re.escape(label) + r"\s*[:：]\s*(.*?)\s*$", txt, re.M)
        if mm:
            val = mm.group(1).strip()
            if key in ("basement_floors", "design_group", "mode_count"):
                try:
                    val = int(float(val))
                except Exception:
                    pass
            elif key in ("seismic_intensity", "characteristic_period", "alpha_max",
                         "period_reduction_factor", "basic_wind_pressure", "shape_coefficient"):
                fv = _to_float(re.sub(r"[^\d.\-].*$", "", val))
                if fv is not None:
                    val = fv
            out[key] = val

    # per-story geometry
    lines = txt.splitlines()
    heights = []
    for i, l in enumerate(lines):
        if "每层几何信息" in l:
            j = i + 1
            while j < len(lines) and "层号" not in lines[j]:
                j += 1
            j += 1
            while j < len(lines):
                t = lines[j].split()
                if len(t) >= 4 and t[0].isdigit() and t[1].isdigit():
                    try:
                        heights.append({"floor": int(t[0]), "height_m": float(t[2]),
                                        "elevation_m": float(t[3])})
                    except Exception:
                        break
                elif heights:
                    break
                j += 1
            break
    out["story_heights"] = heights
    if heights:
        out["total_height_m"] = round(sum(x["height_m"] for x in heights), 6)

    # element counts per floor
    elements = []
    for i, l in enumerate(lines):
        if "每层墙柱梁板数量" in l:
            j = i + 1
            while j < len(lines) and "梁数" not in lines[j]:
                j += 1
            j += 1
            while j < len(lines):
                t = lines[j].split()
                if len(t) >= 6 and t[0].isdigit() and t[1].isdigit():
                    try:
                        elements.append({"floor": int(t[0]), "tower": int(t[1]),
                                         "beams": int(t[2]), "columns": int(t[3]),
                                         "walls": int(t[4]), "slabs": int(t[5])})
                    except Exception:
                        break
                elif elements:
                    break
                j += 1
            break
    out["elements_per_floor"] = elements

    # weights
    weights = []
    for i, l in enumerate(lines):
        if "恒载(kN)" in l and "活载(kN)" in l and "重量(kN)" in l:
            j = i + 1
            while j < len(lines):
                t = lines[j].split()
                if len(t) >= 7 and t[0].isdigit() and t[1].isdigit():
                    try:
                        weights.append({
                            "floor": int(t[0]), "tower": int(t[1]),
                            "dead_kn": float(t[2]), "live_kn": float(t[3]),
                            "weight_kn": float(t[4]), "mass_kn": float(t[5]),
                            "mass_ratio": float(t[6]),
                        })
                    except Exception:
                        break
                else:
                    break
                j += 1
            # totals line
            for k in range(j, min(len(lines), j + 5)):
                m2 = re.search(r"合计:\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*最大上下层质量比\s*[:：]\s*([\d.]+)", lines[k])
                if m2:
                    out["totals"] = {
                        "dead_kn": float(m2.group(1)), "live_kn": float(m2.group(2)),
                        "weight_kn": float(m2.group(3)), "seismic_weight_kn": float(m2.group(4)),
                        "max_mass_ratio": float(m2.group(5)),
                    }
                    break
            break
    out["story_weights"] = weights
    if "totals" not in out and weights:
        out["totals"] = {
            "dead_kn": round(sum(x["dead_kn"] for x in weights), 3),
            "live_kn": round(sum(x["live_kn"] for x in weights), 3),
            "weight_kn": round(sum(x["weight_kn"] for x in weights), 3),
            "seismic_weight_kn": round(sum(x["mass_kn"] for x in weights), 3),
            "max_mass_ratio": max((x["mass_ratio"] for x in weights), default=None),
        }

    # wind forces per floor
    wind_rows = []
    for i, l in enumerate(lines):
        if "0度风(kN)" in l and "90度风(kN)" in l:
            j = i + 1
            while j < len(lines):
                t = lines[j].split()
                if len(t) >= 6 and t[0].isdigit() and t[1].isdigit():
                    try:
                        wind_rows.append({"floor": int(t[0]), "tower": int(t[1]),
                                          "w0_kn": float(t[2]), "w90_kn": float(t[3]),
                                          "w180_kn": float(t[4]), "w270_kn": float(t[5])})
                    except Exception:
                        break
                elif "合计" in lines[j]:
                    m3 = re.search(r"合计:\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", lines[j])
                    if m3:
                        out["wind_base_kn"] = {"0": float(m3.group(1)), "90": float(m3.group(2)),
                                               "180": float(m3.group(3)), "270": float(m3.group(4))}
                    break
                else:
                    break
                j += 1
            break
    out["wind_forces"] = wind_rows
    return out


def _parse_stiffness_rows(seg_lines):
    rows = []
    for l in seg_lines:
        t = l.split()
        if len(t) < 4 or not t[0].isdigit() or not t[1].isdigit():
            if rows:
                break
            continue
        vals = []
        try:
            floor, tower, stiff = int(t[0]), int(t[1]), float(t[2])
            vals = [float(x) for x in t[3:]]
        except Exception:
            if rows:
                break
            continue
        rec = {"floor": floor, "tower": tower, "stiffness": stiff}
        n = len(vals)
        if n == 1:
            rec["seismic_shear_amplify"] = vals[0]
        elif n == 2:
            rec["ratio_to_upper"] = vals[0]
            rec["seismic_shear_amplify"] = vals[1]
        elif n == 3:
            rec["ratio_to_upper"] = vals[0]
            rec["min_ratio_to_upper"] = vals[1]
            rec["seismic_shear_amplify"] = vals[2]
        elif n >= 5:
            rec["ratio_to_upper"] = vals[0]
            rec["min_ratio_to_upper"] = vals[1]
            rec["ratio_to_upper3_avg"] = vals[2]
            rec["min_ratio_to_upper3_avg"] = vals[3]
            rec["seismic_shear_amplify"] = vals[4]
        rows.append(rec)
    return rows


def parse_stiffness(txt):
    out = {}
    for key, marker, next_marker in (
            ("equivalent_shear", "5.1等效剪切刚度比", "5.2侧向刚度比"),
            ("lateral", "5.2侧向刚度比", None)):
        pos = txt.find(marker)
        if pos < 0:
            continue
        sub = txt[pos + len(marker):]
        if next_marker and next_marker in sub:
            sub = sub[:sub.find(next_marker)]
        dirs = {}
        ms = list(re.finditer(r"(\d+)\(度\)方向", sub))
        for idx, m in enumerate(ms):
            a = m.end()
            b = ms[idx + 1].start() if idx + 1 < len(ms) else len(sub)
            seg = sub[a:b].splitlines()
            # find table header
            hdr = None
            for i, l in enumerate(seg):
                if "层侧向刚度" in l and "本层/上层" in l:
                    hdr = i
                    break
            if hdr is None:
                continue
            rows = _parse_stiffness_rows(seg[hdr + 1:])
            if rows:
                dirs[_norm_dir(m.group(1))] = rows
        if dirs:
            out[key] = dirs
    # summary minima
    summary = {}
    for key, dmap in out.items():
        ratios = []
        ratios3 = []
        for d, rows in dmap.items():
            for r in rows:
                if "ratio_to_upper" in r:
                    ratios.append((r["ratio_to_upper"], r["floor"], d))
                if "ratio_to_upper3_avg" in r:
                    ratios3.append((r["ratio_to_upper3_avg"], r["floor"], d))
        if ratios:
            v, f, d = min(ratios)
            summary[key + "_min_ratio_to_upper"] = {"value": v, "floor": f, "direction": d}
        if ratios3:
            v, f, d = min(ratios3)
            summary[key + "_min_ratio_to_upper3_avg"] = {"value": v, "floor": f, "direction": d}
    out["summary"] = summary
    return out


# ---------------------------------------------------------------------------
# 周期和地震作用
# ---------------------------------------------------------------------------
def parse_periods(txt):
    out = {"modes": [], "mode_shapes": []}
    lines = txt.splitlines()
    # 1. periods / participation
    for i, l in enumerate(lines):
        if "折减前振动周期" in l and i + 1 < len(lines):
            j = i + 1
            while j < len(lines):
                t = lines[j].split()
                if len(t) == 8 and t[0].isdigit():
                    try:
                        out["modes"].append({
                            "mode": int(t[0]), "period_s": float(t[1]),
                            "participation_x_pct": float(t[2]), "participation_y_pct": float(t[3]),
                            "participation_torsion_pct": float(t[4]),
                            "cumulative_x_pct": float(t[5]), "cumulative_y_pct": float(t[6]),
                            "cumulative_torsion_pct": float(t[7]),
                        })
                    except Exception:
                        pass
                elif "合计" in l:
                    m = re.search(r"合计:\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)", l)
                    if m:
                        out["mass_participation_total_pct"] = {
                            "x": float(m.group(1)), "y": float(m.group(2)), "torsion": float(m.group(3))}
                elif out["modes"] and t and not t[0].isdigit() and "振型" not in l and "合计" not in l:
                    break
                j += 1
            break
    if out["modes"]:
        ps = [m["period_s"] for m in out["modes"]]
        out["T1"] = ps[0]
        out["T2"] = ps[1] if len(ps) > 1 else None
        out["T3"] = ps[2] if len(ps) > 2 else None
        out["max_period_s"] = max(ps)

    # 2. translation / torsion coefficients
    for i, l in enumerate(lines):
        if l.strip().startswith("2.平动系数和扭转系数"):
            j = i + 1
            while j < len(lines):
                m = re.match(r"^\s*(\d+)\s+([\d.]+)\s+([-\d.]+)\s+([\d.]+)\(([-\d.]+)\+([-\d.]+)\)\s+([\d.]+)\s*$", lines[j])
                if m:
                    out["mode_shapes"].append({
                        "mode": int(m.group(1)), "period_s": float(m.group(2)),
                        "angle_deg": float(m.group(3)), "translation": float(m.group(4)),
                        "translation_x": float(m.group(5)), "translation_y": float(m.group(6)),
                        "torsion": float(m.group(7)),
                    })
                elif out["mode_shapes"] and re.match(r"^\s*-{5,}", lines[j]):
                    break
                elif out["mode_shapes"] and not re.match(r"^\s*\d", lines[j]) and lines[j].strip():
                    break
                j += 1
            break

    m = re.search(r"扭转第1周期/平动第1周期\s*=\s*([\d.]+)/([\d.]+)\s*=\s*([\d.]+)%", txt)
    if m:
        out["torsion_to_translation_period_ratio"] = {
            "torsion_first_period_s": float(m.group(1)),
            "translation_first_period_s": float(m.group(2)),
            "ratio_pct": float(m.group(3)),
            "ratio": round(float(m.group(3)) / 100.0, 6),
        }
    m = re.search(r"本塔最不利地震方向\s*=\s*([-\d.]+)\s*度", txt)
    if m:
        out["worst_seismic_direction_deg"] = float(m.group(1))

    # total earthquake actions per direction
    totals = {}
    cur = None
    for l in lines:
        m = re.match(r"^\s*([\d.]+)度总的地震作用", l)
        if m:
            cur = _norm_dir(m.group(1))
            totals[cur] = {"direction_deg": float(m.group(1))}
            continue
        if cur:
            mx = re.search(r"X方向作用\s*=\s*([-\d.]+)\s*\(kN\)", l)
            my = re.search(r"Y方向作用\s*=\s*([-\d.]+)\s*\(kN\)", l)
            mt = re.search(r"扭矩\s*=\s*([-\d.]+)\s*\(kN\.m\)", l)
            if mx:
                totals[cur]["x_kn"] = float(mx.group(1))
            if my:
                totals[cur]["y_kn"] = float(my.group(1))
            if mt:
                totals[cur]["torsion_knm"] = float(mt.group(1))
    if totals:
        out["earthquake_totals"] = totals

    # 4. response spectrum result stories
    resp = {}
    for i, l in enumerate(lines):
        if "地震反应谱分析结果" in l and i > 0:
            # only body (last occurrence)
            pass
    idxs = [i for i, l in enumerate(lines) if "地震反应谱分析结果" in l.strip()]
    if idxs:
        i = idxs[-1]
        cur = None
        j = i + 1
        while j < len(lines):
            l = lines[j]
            m = re.match(r"^\s*([\d.]+)度方向", l)
            if m:
                cur = _norm_dir(m.group(1))
                resp[cur] = []
            else:
                t = l.split()
                if cur is not None and len(t) == 6 and t[0].isdigit() and t[1].isdigit():
                    try:
                        resp[cur].append({
                            "floor": int(t[0]), "tower": int(t[1]),
                            "seismic_force_kn": float(t[2]), "seismic_shear_kn": float(t[3]),
                            "overturning_moment_knm": float(t[4]),
                            "equivalent_lateral_force_kn": float(t[5]),
                        })
                    except Exception:
                        pass
                elif cur is not None and resp[cur] and not t and j + 1 < len(lines) and "度方向" in lines[j + 1]:
                    pass
            j += 1
    if resp:
        out["response_spectrum"] = resp
    return out


# ---------------------------------------------------------------------------
# 结构位移
# ---------------------------------------------------------------------------
def parse_displacement(txt):
    out = {"wind": {}, "seismic": {}, "gravity": {}, "summary": {}}
    lines = txt.splitlines()
    cases = []
    cur = None
    last_story = None
    for raw in lines:
        l = raw.rstrip("\n")
        m = re.match(r"^\s*工况\s+(\d+)\s+--\s+(.+?)\s*$", l)
        if m:
            if cur is not None:
                cases.append(cur)
            label = m.group(2).strip()
            cat = "other"
            if "风" in label:
                cat = "wind"
            elif "地震" in label:
                cat = "seismic"
            elif "恒" in label:
                cat = "gravity_dead"
            elif "活" in label:
                cat = "gravity_live"
            cur = {"case_no": int(m.group(1)), "label": label, "category": cat, "stories": []}
            last_story = None
            continue
        if cur is None:
            continue
        ms = re.search(r"最大层间位移角\s*=\s*1/\s*(\d+)\s*\(及其层号\s*=\s*(\d+)\)", l)
        if ms:
            cur["max_interstory_drift_denominator"] = int(ms.group(1))
            cur["max_interstory_drift_angle"] = "1/%d" % int(ms.group(1))
            cur["max_interstory_drift_floor"] = int(ms.group(2))
            cur["max_interstory_drift_ratio"] = round(1.0 / int(ms.group(1)), 8) if int(ms.group(1)) > 0 else None
            continue
        mg = re.search(r"最大位移\s*=\s*([\d.]+)\s*mm\s*\(及其层号\s*=\s*(\d+)\)", l)
        if mg:
            cur["max_displacement_mm"] = float(mg.group(1))
            cur["max_displacement_floor"] = int(mg.group(2))
            continue
        if cur["category"] in ("wind", "seismic"):
            ma = re.match(r"^\s{0,8}(\d+)\s+(\d+)\s+(\S+)\s+(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\s*$", l)
            if ma:
                last_story = {
                    "floor": int(ma.group(1)), "tower": int(ma.group(2)),
                    "component": ma.group(3), "component_id": int(ma.group(4)),
                    "max_horizontal_disp_mm": float(ma.group(5)),
                    "avg_horizontal_disp_mm": float(ma.group(6)),
                    "story_disp_ratio": float(ma.group(7)),
                    "story_height_mm": float(ma.group(8)),
                }
                cur["stories"].append(last_story)
                continue
            mb = re.match(r"^\s+(\S+)\s+(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+1/\s*(\d+)\s+([-\d.]+)\s*$", l)
            if mb and last_story is not None:
                last_story.update({
                    "interstory_component": mb.group(1),
                    "interstory_component_id": int(mb.group(2)),
                    "max_interstory_disp_mm": float(mb.group(3)),
                    "avg_interstory_disp_mm": float(mb.group(4)),
                    "interstory_disp_ratio": float(mb.group(5)),
                    "interstory_drift_denominator": int(mb.group(6)),
                    "interstory_drift_angle": "1/%d" % int(mb.group(6)),
                    "interstory_drift_ratio": round(1.0 / int(mb.group(6)), 8) if int(mb.group(6)) > 0 else None,
                    "harmful_disp_pct": float(mb.group(7)),
                })
                continue
    if cur is not None:
        cases.append(cur)

    for c in cases:
        if c["category"] == "wind":
            md = re.search(r"(\d+)\s*度", c["label"])
            key = _norm_dir(md.group(1)) if md else c["label"]
            out["wind"][key] = c
        elif c["category"] == "seismic":
            md = re.search(r"(\d+)\s*度", c["label"])
            key = _norm_dir(md.group(1)) if md else c["label"]
            out["seismic"][key] = c
        elif c["category"].startswith("gravity"):
            out["gravity"][c["category"].replace("gravity_", "")] = c

    # final summary lines e.g. "0方向风  =  1/5314(及其层号=2)"
    stated = {}
    for l in lines:
        m = re.search(r"^\s*(\d+)方向(风|地震)\s*=\s*1/\s*(\d+)\s*\(及其层号\s*=\s*(\d+)\)", l)
        if m:
            cat = "wind" if m.group(2) == "风" else "seismic"
            stated.setdefault(cat, {})[_norm_dir(m.group(1))] = {
                "denominator": int(m.group(3)), "angle": "1/%d" % int(m.group(3)), "floor": int(m.group(4))}
    if stated:
        out["summary"]["stated"] = stated

    def worst(dmap):
        best = None
        for d, c in dmap.items():
            den = c.get("max_interstory_drift_denominator")
            if den and (best is None or den < best[0]):
                best = (den, d, c.get("max_interstory_drift_floor"))
        if best is None:
            return None
        den, d, fl = best
        return {"denominator": den, "angle": "1/%d" % den, "direction": d, "floor": fl,
                "drift_ratio": round(1.0 / den, 8) if den else None}
    out["summary"]["wind_worst"] = worst(out["wind"])
    out["summary"]["seismic_worst"] = worst(out["seismic"])
    return out


# ---------------------------------------------------------------------------
# 水平力效应验算
# ---------------------------------------------------------------------------
def _body_after_heading(lines, title):
    pat = re.compile(r"^\s*\d+\.\s*" + re.escape(title) + r"\s*$")
    idxs = [i for i, l in enumerate(lines) if pat.match(l)]
    if not idxs:
        return []
    start = idxs[-1] + 1
    end = len(lines)
    for j in range(start, len(lines)):
        if re.match(r"^\d+\.\S", lines[j]):
            end = j
            break
    return lines[start:end]


def parse_horizontal_force(txt):
    lines = txt.splitlines()
    out = {"shear_weight_ratio": {}, "bearing_capacity_ratio": {},
           "max_axial_load_ratio": [], "overturning_moment": {}}

    # 1. shear-weight ratio
    body = _body_after_heading(lines, "地震作用的剪重比")
    cur = None
    for l in body:
        m = re.match(r"^\s*([\d.]+)度地震方向", l)
        if m:
            cur = {"direction_deg": float(m.group(1)), "period_s": None, "stories": []}
            out["shear_weight_ratio"][_norm_dir(m.group(1))] = cur
            continue
        if cur is not None:
            mp = re.search(r"基本周期\s*=\s*([\d.]+)\s*秒", l)
            if mp:
                cur["period_s"] = float(mp.group(1))
            t = l.split()
            if len(t) == 7 and t[0].isdigit() and t[1].isdigit():
                try:
                    cur["stories"].append({
                        "floor": int(t[0]), "tower": int(t[1]),
                        "story_shear_kn": float(t[2]), "gravity_kn": float(t[3]),
                        "shear_weight_ratio_pct": float(t[4]),
                        "min_required_pct": float(t[5]), "adjust_factor": float(t[6]),
                    })
                except Exception:
                    pass

    # 2. overturning moment
    body = _body_after_heading(lines, "倾覆力矩")
    cur = None
    for l in body:
        m = re.match(r"^\s*([\d.]+)度(地震|风)方向", l)
        if m:
            kind = "seismic" if m.group(2) == "地震" else "wind"
            cur = {"kind": kind, "direction_deg": float(m.group(1)), "stories": []}
            out["overturning_moment"].setdefault(kind, {})[_norm_dir(m.group(1))] = cur
            continue
        t = l.split()
        if cur is not None and len(t) >= 4 and t[0].isdigit() and t[1].isdigit():
            try:
                cur["stories"].append({
                    "floor": int(t[0]), "tower": int(t[1]),
                    "total_moment_knm": float(t[2]), "column_moment_knm": float(t[3]),
                })
            except Exception:
                pass

    # 5. bearing capacity ratio
    body = _body_after_heading(lines, "楼层层间抗侧力结构的承载力比值")
    cur = None
    for l in body:
        m = re.match(r"^\s*(\d+)\(度\)方向", l)
        if m:
            cur = []
            out["bearing_capacity_ratio"][_norm_dir(m.group(1))] = cur
            continue
        t = l.split()
        if cur is not None and len(t) >= 3 and t[0].isdigit() and t[1].isdigit():
            try:
                rec = {"floor": int(t[0]), "tower": int(t[1]),
                       "story_capacity_kn": float(t[2])}
                if len(t) >= 4:
                    rec["ratio_to_upper"] = float(t[3])
                if len(t) >= 5:
                    rec["min_ratio"] = float(t[4])
                cur.append(rec)
            except Exception:
                pass

    # max axial load ratio
    body = _body_after_heading(lines, "最大剪力墙(柱)轴压比")
    for l in body:
        for m in re.finditer(r"层(\d+)(柱|墙)(\d+)轴压比\s*=\s*([\d.]+)", l):
            out["max_axial_load_ratio"].append({
                "floor": int(m.group(1)), "component": m.group(2),
                "component_id": int(m.group(3)), "value": float(m.group(4))})
    if out["max_axial_load_ratio"]:
        top = max(out["max_axial_load_ratio"], key=lambda x: x["value"])
        out["max_axial_load_ratio_max"] = top
    return out


# ---------------------------------------------------------------------------
# 超筋超限警告
# ---------------------------------------------------------------------------
def parse_super_rebar(txt):
    items = []
    rx = re.compile(r"^\s*(\d+)\.\s*层(\d+)(柱|梁|墙|板)(\d+)\s*--\s*(.+?)\s*$")
    for l in txt.splitlines():
        m = rx.match(l)
        if not m:
            continue
        idx, floor, kind, cid, rest = int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4)), m.group(5)
        itype = "其他"
        value = limit = None
        detail = None
        if "轴压比" in rest:
            itype = "轴压比"
            mm = re.search(r"轴压比\s*([\d.]+)\s*>\s*([\d.]+)", rest)
            if mm:
                value, limit = float(mm.group(1)), float(mm.group(2))
        elif "γRE" in rest or "γre" in rest:
            itype = "抗剪截面"
            mm = re.search(r"([\d.]+)\s*>\s*[^=]*=\s*([\d.]+)", rest)
            if mm:
                value, limit = float(mm.group(1)), float(mm.group(2))
            detail = rest
        else:
            mm = re.search(r"([\d.]+)\s*>\s*([\d.]+)", rest)
            if mm:
                value, limit = float(mm.group(1)), float(mm.group(2))
            if "=" in rest:
                itype = rest.split("=")[0].strip() or "其他"
            detail = rest
        items.append({
            "index": idx, "floor": floor, "component": kind, "component_id": cid,
            "type": itype, "value": value, "limit": limit, "detail": detail, "raw": rest,
        })
    by_type = {}
    by_floor = {}
    for it in items:
        by_type[it["type"]] = by_type.get(it["type"], 0) + 1
        by_floor[str(it["floor"])] = by_floor.get(str(it["floor"]), 0) + 1
    return {"count": len(items), "by_type": by_type, "by_floor": by_floor, "items": items}


# ---------------------------------------------------------------------------
# per-floor section results files
# ---------------------------------------------------------------------------
def collect_section_results(pdir, prefix):
    out = []
    pat = os.path.join(pdir, prefix + "_层*构件截面计算结果.txt")
    rx = re.compile(re.escape(prefix) + r"_层(\d+)构件截面计算结果\.txt$")
    for p in glob.glob(pat):
        b = os.path.basename(p)
        m = rx.match(b)
        if not m:
            continue
        st = os.stat(p)
        try:
            nlines = sum(1 for _ in open(p, "rb"))
        except Exception:
            nlines = None
        out.append({"floor": int(m.group(1)), "file": b, "size": st.st_size,
                    "mtime": st.st_mtime, "lines": nlines})
    out.sort(key=lambda x: x["floor"])
    return out


# ---------------------------------------------------------------------------
# public API
# ---------------------------------------------------------------------------
def collect_metrics(prj_path):
    prj = os.path.abspath(prj_path)
    pdir = os.path.dirname(prj)
    prefix = os.path.splitext(os.path.basename(prj))[0]
    warnings = []

    def path(suffix):
        return os.path.join(pdir, prefix + suffix)

    metrics = {
        "source": {"prj": prj, "project": prefix, "project_dir": pdir,
                   "collected_at": time.strftime("%Y-%m-%d %H:%M:%S")},
        "warnings": warnings,
    }

    def load(suffix, required=False):
        p = path(suffix)
        if not os.path.isfile(p) or os.path.getsize(p) == 0:
            if required:
                warnings.append("missing/empty: " + os.path.basename(p))
            return None
        return _read_gbk(p)

    txt = load("_结构信息.txt", True)
    if txt:
        floors = parse_floors_info(txt)
        floors["stiffness"] = parse_stiffness(txt)
        metrics["floors"] = floors

    txt = load("_周期和地震作用.txt", True)
    if txt:
        metrics["periods"] = parse_periods(txt)

    txt = load("_结构位移.txt", True)
    if txt:
        metrics["drift"] = parse_displacement(txt)

    txt = load("_水平力效应验算.txt", False)
    if txt:
        metrics["horizontal_force"] = parse_horizontal_force(txt)

    txt = load("_超筋超限警告.txt", False)
    if txt is not None:
        metrics["super_rebar"] = parse_super_rebar(txt)
    else:
        metrics["super_rebar"] = {"count": 0, "by_type": {}, "by_floor": {}, "items": []}

    secs = collect_section_results(pdir, prefix)
    metrics["section_results"] = {"count": len(secs), "files": secs}
    nfloor = (metrics.get("floors") or {}).get("total_floors")
    metrics["section_results"]["complete"] = bool(nfloor and len(secs) >= nfloor)

    # compact top-level key metrics for downstream consumption
    summary = {}
    per = metrics.get("periods") or {}
    if per:
        summary["T1_s"] = per.get("T1")
        summary["T2_s"] = per.get("T2")
        summary["T3_s"] = per.get("T3")
        tr = per.get("torsion_to_translation_period_ratio")
        if tr:
            summary["torsion_to_translation_ratio"] = tr.get("ratio")
    dr = metrics.get("drift") or {}
    if dr:
        sw = (dr.get("summary") or {}).get("seismic_worst") or {}
        ww = (dr.get("summary") or {}).get("wind_worst") or {}
        if sw:
            summary["seismic_max_interstory_drift_angle"] = sw.get("angle")
            summary["seismic_max_interstory_drift_denominator"] = sw.get("denominator")
            summary["seismic_max_drift_direction"] = sw.get("direction")
            summary["seismic_max_drift_floor"] = sw.get("floor")
        if ww:
            summary["wind_max_interstory_drift_angle"] = ww.get("angle")
            summary["wind_max_interstory_drift_denominator"] = ww.get("denominator")
            summary["wind_max_drift_direction"] = ww.get("direction")
            summary["wind_max_drift_floor"] = ww.get("floor")
    fl = metrics.get("floors") or {}
    if fl:
        summary["total_floors"] = fl.get("total_floors")
        summary["total_height_m"] = fl.get("total_height_m")
        tot = fl.get("totals") or {}
        if tot:
            summary["total_weight_kn"] = tot.get("weight_kn")
        st = ((fl.get("stiffness") or {}).get("summary") or {})
        if "lateral_min_ratio_to_upper" in st:
            summary["min_stiffness_ratio_to_upper"] = st["lateral_min_ratio_to_upper"]["value"]
            summary["min_stiffness_ratio_to_upper_floor"] = st["lateral_min_ratio_to_upper"]["floor"]
        if "lateral_min_ratio_to_upper3_avg" in st:
            summary["min_stiffness_ratio_to_upper3_avg"] = st["lateral_min_ratio_to_upper3_avg"]["value"]
    sr = metrics.get("super_rebar") or {}
    summary["super_rebar_count"] = sr.get("count", 0)
    summary["super_rebar_by_type"] = sr.get("by_type", {})
    hf = metrics.get("horizontal_force") or {}
    if hf.get("max_axial_load_ratio_max"):
        summary["max_axial_load_ratio"] = hf["max_axial_load_ratio_max"]["value"]
    metrics["summary"] = summary
    return metrics


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print("usage: results.py <prj> [out.json]")
        sys.exit(1)
    prj = sys.argv[1]
    m = collect_metrics(prj)
    if len(sys.argv) >= 3:
        out = sys.argv[2]
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=1)
        print("wrote", out)
    else:
        print(json.dumps(m, ensure_ascii=False, indent=1))
