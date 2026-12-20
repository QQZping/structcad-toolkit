# -*- coding: utf-8 -*-
"""Smoke tests: parser, report builder, audit suite and MCP stdio server.

Run:  python -m unittest discover -s tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from structcad import audit, gssap, report  # noqa: E402

SAMPLE = os.path.join(ROOT, "examples", "gssap_sample.txt")


class TestParser(unittest.TestCase):
    def test_parse_sample(self):
        with open(SAMPLE, "rb") as f:
            txt = f.read().decode("gbk", "replace")
        items = gssap.parse_gssap(txt)
        kinds = [it[0] for it in items]
        self.assertIn("kv", kinds)
        self.assertIn("table", kinds)
        self.assertIn("modesum", kinds)
        # drop per-mode blocks
        items2 = gssap.drop_modesum(items)
        self.assertNotIn("modesum", [it[0] for it in items2])
        tables = [it[1] for it in items2 if it[0] == "table"]
        self.assertGreaterEqual(len(tables), 2)
        # wind table: header + 2 rows + 合计 row, total mapped to its columns
        wind = tables[1]
        self.assertEqual(wind["ncols"], 4)
        last = wind["rows"][-1]
        self.assertEqual(last[0], "合计")
        self.assertEqual(last[2], "35.79")
        self.assertEqual(last[3], "16.45")
        # kv pairs
        kv = [it[1] for it in items2 if it[0] == "kv"][0]
        d = dict(kv)
        self.assertEqual(d.get("结构形式"), "剪力墙结构")

    def test_json_view(self):
        with open(SAMPLE, "rb") as f:
            txt = f.read().decode("gbk", "replace")
        data = gssap.items_to_json(gssap.drop_modesum(gssap.parse_gssap(txt)))
        s = json.dumps(data, ensure_ascii=False)
        self.assertIn("风荷载", s)


class TestBookAndAudit(unittest.TestCase):
    def test_build_and_audit(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = os.path.join(td, "demo.pdf")
            with open(SAMPLE, "rb") as f:
                txt = f.read().decode("gbk", "replace")
            bk = report.Book(pdf, title="demo", header="demo header")
            bk.cover([("演示文档", 24, report.HEI)], [("单元测试", 14, report.SONG)], "2026")
            bk.h1("1  结构总信息")
            bk.p("本章为单元测试自动生成的正文，用于验证目录点线、表格排版与版面审计功能是否正常工作。")
            bk.gssap(txt)
            bk.h1("2  结论")
            bk.p("测试结论：解析、排版、目录页码与版面审计流程均可用。")
            bk.build(toc_title="目  录")

            res = audit.audit_all(pdf, toc_pages=1, fill_low=0.05, text_low_min=20)
            self.assertTrue(res["overlap"]["ok"], res["overlap"]["hits"][:3])
            self.assertTrue(res["blank"]["ok"], res["blank"])
            self.assertTrue(res["kinsoku"]["ok"], res["kinsoku"])
            self.assertTrue(res["toc"]["ok"], res["toc"]["details"])
            self.assertGreaterEqual(res["toc"]["entries"], 2)
            self.assertTrue(res["fill"]["ok"], res["fill"]["low"])


class TestMcpServer(unittest.TestCase):
    def test_stdio_handshake(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = os.path.join(td, "demo.pdf")
            bk = report.Book(pdf, title="mcp demo")
            bk.cover([("MCP 测试", 24, report.HEI)], [], "2026")
            bk.h1("1  概述")
            bk.p("用于 MCP 冒烟测试的最小文档。")
            bk.build()

            # fake GSCAD project with fresh model + outputs for provenance tools
            from structcad import provenance
            prj = os.path.join(td, "Tower.prj")
            for name in ("Tower.prj", "Tower.gsp", "gsgen_120000.cmd"):
                with open(os.path.join(td, name), "w", encoding="utf-8") as f:
                    f.write(name)
            for p in provenance.find_outputs(prj):
                with open(p, "w", encoding="utf-8") as f:
                    f.write("output")
            manifest = os.path.join(td, "run_manifest.json")

            env = dict(os.environ)
            env["PYTHONPATH"] = ROOT + os.pathsep + env.get("PYTHONPATH", "")
            proc = subprocess.Popen([sys.executable, "-m", "structcad", "mcp"], cwd=ROOT, env=env,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            msgs = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                 "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                            "clientInfo": {"name": "test", "version": "0"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                 "params": {"name": "pdf_audit", "arguments": {"pdf": pdf, "fill_low": 0.0, "text_low_min": 0}}},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                 "params": {"name": "provenance_manifest",
                            "arguments": {"prj": prj, "since": str(time.time() - 10), "out": manifest}}},
                {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                 "params": {"name": "provenance_verify", "arguments": {"manifest": manifest}}},
                {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                 "params": {"name": "deliverable_score", "arguments": {"dir": td}}},
            ]
            inp = "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in msgs).encode("utf-8")
            out, err = proc.communicate(inp, timeout=60)
            lines = [json.loads(l) for l in out.decode("utf-8").splitlines() if l.strip()]
            self.assertGreaterEqual(len(lines), 6)
            by_id = {m.get("id"): m for m in lines}
            self.assertIn("result", by_id[1])
            self.assertEqual(by_id[1]["result"]["serverInfo"]["name"], "structcad-toolkit")
            names = [t["name"] for t in by_id[2]["result"]["tools"]]
            for tool in ("pdf_audit", "gssap_parse", "gscad_compute", "provenance_manifest", "provenance_verify",
                         "deliverable_score"):
                self.assertIn(tool, names)
            res = by_id[3]["result"]
            self.assertFalse(res.get("isError"))
            payload = json.loads(res["content"][0]["text"])
            self.assertTrue(payload["blank"]["ok"])
            res4 = by_id[4]["result"]
            self.assertFalse(res4.get("isError"), res4)
            p4 = json.loads(res4["content"][0]["text"])
            self.assertTrue(p4["fresh_ok"], p4)
            self.assertTrue(p4["model_ok"], p4)
            res5 = by_id[5]["result"]
            self.assertFalse(res5.get("isError"), res5)
            p5 = json.loads(res5["content"][0]["text"])
            self.assertTrue(p5["ok"], p5.get("violations"))
            res6 = by_id[6]["result"]
            self.assertFalse(res6.get("isError"), res6)
            p6 = json.loads(res6["content"][0]["text"])
            self.assertEqual(p6["schema"], "structcad-score/1")
            self.assertGreaterEqual(p6["score"], 0.0)
            self.assertLessEqual(p6["score"], 100.0)


class TestDrawingAndQaGate(unittest.TestCase):
    def test_sheet_and_gate(self):
        with tempfile.TemporaryDirectory() as td:
            from reportlab.lib.pagesizes import A2, landscape
            from reportlab.pdfgen import canvas
            from structcad import drawing as dr, qa
            pdf = os.path.join(td, "sheet.pdf")
            pw, ph = landscape(A2)
            c = canvas.Canvas(pdf, pagesize=(pw, ph))
            dr.frame_sheet(c, pw, ph, "结施-01", "测试模板图", scale="1:120", proj="测试工程", signer="张三")
            xs, xlb = [0.0, 4.0, 8.0], ["1", "2", "3"]
            ys, ylb = [0.0, 5.0], ["A", "B"]
            v = dr.View(c, -4, -4, 12, 9, (215, 310, 1080, 960))
            dr.axis_grid(c, v, xs, ys, xlb, ylb, x_off=(26, 46, 66), y_off=(26, 46, 66),
                         bubble_off=88, bottom=True, left=True)
            walls = [{"x1": 0, "y1": 0, "x2": 8, "y2": 0, "t": 0.2},
                     {"x1": 0, "y1": 0, "x2": 0, "y2": 5, "t": 0.2},
                     {"x1": 8, "y1": 0, "x2": 8, "y2": 5, "t": 0.2},
                     {"x1": 0, "y1": 5, "x2": 8, "y2": 5, "t": 0.2}]
            dr.draw_walls(v, walls, fill=0.42)
            dr.draw_beams(v, [{"x1": 0, "y1": 2.5, "x2": 8, "y2": 2.5}])
            dr.arrow(c, v.X(4.6), v.Y(2.5) + 16, v.X(4.6), v.Y(2.5) + 2)
            c.setFont(report.SONG, 6)
            c.drawCentredString(v.X(4.6), v.Y(2.5) + 24, "KL1 300×600")
            c.showPage()
            c.save()
            rep = qa.gate(pdf, fill_low=0.20)
            self.assertTrue(rep["ok"], rep["violations"])


class TestProvenance(unittest.TestCase):
    @staticmethod
    def _write_outputs(prj, ts):
        from structcad import provenance
        for p in provenance.find_outputs(prj):
            with open(p, "w", encoding="utf-8") as f:
                f.write("gssap output")
            os.utime(p, (ts, ts))

    @staticmethod
    def _write_model(td, ts, cmd="gsgen_120000.cmd"):
        for name in ("Tower.prj", "Tower.gsp", cmd):
            p = os.path.join(td, name)
            with open(p, "w", encoding="utf-8") as f:
                f.write(name)
            os.utime(p, (ts, ts))

    def test_fresh_run_then_tampered(self):
        from structcad import provenance
        with tempfile.TemporaryDirectory() as td:
            prj = os.path.join(td, "Tower.prj")
            now = time.time()
            self._write_model(td, now + 1)
            self._write_outputs(prj, now + 1)
            man = provenance.create_manifest(prj, since=now)
            self.assertTrue(man["fresh_ok"])
            self.assertTrue(man["outputs_ok"] and man["model_ok"])
            rep = provenance.verify_manifest(man["manifest_path"])
            self.assertTrue(rep["ok"], rep["violations"])
            # output replaced after manifest -> hash mismatch
            p0 = provenance.find_outputs(prj)[0]
            with open(p0, "a", encoding="utf-8") as f:
                f.write("tampered")
            rep = provenance.verify_manifest(man["manifest_path"])
            self.assertFalse(rep["ok"])
            self.assertTrue(any(v["check"] == "changed" for v in rep["violations"]))
            # model file changed after manifest -> hash mismatch
            with open(os.path.join(td, "Tower.gsp"), "a", encoding="utf-8") as f:
                f.write("tampered")
            rep = provenance.verify_manifest(man["manifest_path"])
            self.assertTrue(any(v["check"] == "model_changed" for v in rep["violations"]))

    def test_old_model_with_fresh_outputs_fails(self):
        from structcad import provenance
        with tempfile.TemporaryDirectory() as td:
            prj = os.path.join(td, "Tower.prj")
            now = time.time()
            # model from an hour ago (old .prj/.gsp + old gsgen cmd), outputs just written
            self._write_model(td, now - 3600)
            self._write_outputs(prj, now + 1)
            man = provenance.create_manifest(prj, since=now - 60)
            self.assertTrue(man["outputs_ok"])
            self.assertFalse(man["model_ok"])
            self.assertFalse(man["fresh_ok"])
            rep = provenance.verify_manifest(man["manifest_path"])
            self.assertFalse(rep["ok"])
            self.assertFalse(rep["model_ok"])
            checks = [v["check"] for v in rep["violations"]]
            self.assertIn("model_stale", checks)
            self.assertIn("model_no_new_gsgen", checks)

    def test_stale_outputs_fail_even_with_fresh_model(self):
        from structcad import provenance
        with tempfile.TemporaryDirectory() as td:
            prj = os.path.join(td, "Tower.prj")
            now = time.time()
            self._write_model(td, now + 1)
            self._write_outputs(prj, now - 3600)
            man = provenance.create_manifest(prj, since=now - 60)
            self.assertFalse(man["outputs_ok"])
            self.assertTrue(man["model_ok"])
            self.assertFalse(man["fresh_ok"])
            rep = provenance.verify_manifest(man["manifest_path"])
            self.assertFalse(rep["ok"])
            self.assertTrue(any(v["check"] == "fresh_ok" for v in rep["violations"]))

    def test_qa_gate_blocks_old_model_and_passes_fresh(self):
        from structcad import provenance, qa
        with tempfile.TemporaryDirectory() as td:
            prj = os.path.join(td, "Tower.prj")
            mpath = os.path.join(td, "run_manifest.json")
            spec = {"provenance": {"manifest": "run_manifest.json"}, "files": []}
            now = time.time()
            self._write_model(td, now - 3600)
            self._write_outputs(prj, now + 1)
            provenance.create_manifest(prj, since=now - 60, out_path=mpath)
            rep = qa.gate_many(spec, base_dir=td)
            self.assertFalse(rep["ok"])
            self.assertFalse(rep["provenance"]["ok"])
            self.assertIn("QA GATE: FAIL", qa.format_report(rep))
            # rebuild model this run -> pass
            self._write_model(td, now + 2)
            self._write_outputs(prj, now + 2)
            provenance.create_manifest(prj, since=now, out_path=mpath)
            rep = qa.gate_many(spec, base_dir=td)
            self.assertTrue(rep["ok"], qa.format_report(rep))
            self.assertIn("QA GATE: PASS", qa.format_report(rep))

    def test_legacy_manifest_rejected(self):
        from structcad import provenance
        with tempfile.TemporaryDirectory() as td:
            prj = os.path.join(td, "Tower.prj")
            now = time.time()
            self._write_model(td, now + 1)
            self._write_outputs(prj, now + 1)
            man = provenance.create_manifest(prj, since=now)
            man["schema"] = "structcad-run-manifest/1"
            p = os.path.join(td, "legacy.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(man, f, ensure_ascii=False)
            rep = provenance.verify_manifest(p)
            self.assertFalse(rep["ok"])
            self.assertTrue(any(v["check"] == "schema" for v in rep["violations"]))


class TestDxfExtract(unittest.TestCase):
    def test_extract_dxf(self):
        try:
            import ezdxf
        except ImportError:
            self.skipTest("ezdxf not installed (pip install -e .[cad])")
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "dwg_extract", os.path.join(ROOT, "adapters", "autocad", "dwg_extract.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as td:
            dxf = os.path.join(td, "t.dxf")
            doc = ezdxf.new("R2010")
            doc.layers.add("WALL")
            msp = doc.modelspace()
            msp.add_line((0, 0), (1000, 0), dxfattribs={"layer": "WALL"})
            msp.add_text("A", dxfattribs={"layer": "AXIS"}).set_placement((10, 20))
            msp.add_lwpolyline([(0, 0), (100, 0), (100, 100)], close=True, dxfattribs={"layer": "WALL"})
            doc.saveas(dxf)
            out = os.path.join(td, "plan_raw.json")
            d = mod.extract(dxf, out_json=out)
            self.assertEqual(len(d["lines"]), 1)
            self.assertEqual(d["lines"][0]["layer"], "WALL")
            self.assertEqual(len(d["polylines"]), 1)
            self.assertTrue(d["polylines"][0]["closed"])
            self.assertTrue(any(t["text"] == "A" for t in d["texts"]))
            self.assertTrue(os.path.isfile(out))


class TestTableStandards(unittest.TestCase):
    def test_tables_auto_full_width(self):
        from structcad import report
        with tempfile.TemporaryDirectory() as td:
            pdf = os.path.join(td, "t.pdf")
            bk = report.Book(pdf, title="table test")
            bk.cover([("表格标准测试", 22, report.HEI)], [], "2026")
            bk.h1("1  表格标准")
            bk.p("用于验证普通表格与键值表格自动拉满版心宽度的测试段落，包含足够的正文字符以通过空白页检查。")
            bk.table([["项目", "取值", "备注"], ["A", "1", "示例"], ["B", "2", "示例"]],
                     widths=[10, 20, 30], fs=8.0)
            bk.table([["甲", "乙"], ["1", "2"]], widths=None, fs=8.0)
            bk.kv_table([("项目一", "值一"), ("项目二", "值二")], fs=8.0)
            tables = [f for f in bk.story if hasattr(f, "_argW") and f._argW]
            self.assertGreaterEqual(len(tables), 3)
            body = 595.2756 - 22 * 72 / 25.4 - 20 * 72 / 25.4  # 476.2pt on A4
            for t in tables:
                self.assertAlmostEqual(sum(t._argW), body, delta=0.8)
            bk.build()
            res = audit.audit_all(pdf, fill_low=0.05, text_low_min=10)
            self.assertTrue(res["ok"], audit.format_report(res))


class TestSheetQuality(unittest.TestCase):
    def test_label_placer_avoids_obstacle(self):
        from reportlab.lib.pagesizes import A2, landscape
        from reportlab.pdfgen import canvas
        from structcad import drawing as dr
        pw, ph = landscape(A2)
        with tempfile.TemporaryDirectory() as td:
            pdf = os.path.join(td, "p.pdf")
            c = canvas.Canvas(pdf, pagesize=(pw, ph))
            inner = dr.inner_frame_rect(pw, ph)
            self.assertGreater(inner[0], 70)
            self.assertLess(inner[2], pw - 28)
            pl = dr.LabelPlacer(bounds=inner, pad=1.0)
            ax, ay = 600.0, 500.0
            pl.add_rect(ax - 60, ay + 5, ax + 60, ay + 40)  # blocks "up"
            res = pl.place(c, ax, ay, ["Q1(2排)200"], fs=5.4, prefer=("up", "right", "down", "left"),
                           offsets=(10.0, 18.0, 28.0))
            self.assertIsNotNone(res)
            self.assertEqual(res["dir"], "right")
            x0, y0, x1, y1 = res["rect"]
            self.assertFalse(x0 < ax + 60 and x1 > ax - 60 and y0 < ay + 40 and y1 > ay + 5)
            c.showPage()
            c.save()

    def test_sheet_gate_catches_violations(self):
        from reportlab.lib.pagesizes import A2, landscape
        from reportlab.pdfgen import canvas
        from structcad import drawing as dr, qa, audit
        pw, ph = landscape(A2)
        with tempfile.TemporaryDirectory() as td:
            good = os.path.join(td, "good.pdf")
            c = canvas.Canvas(good, pagesize=(pw, ph))
            dr.frame_sheet(c, pw, ph, "结施-01", "测试图", scale="1:120", proj="测试工程", signer="张三")
            dr.txt(c, 200, 400, "正常标注文字", size=6.0)
            c.showPage()
            c.save()
            rep = qa.gate(good, fill_low=0.05, text_low_min=3, sheet={"min_font": 4.5})
            self.assertTrue(rep["ok"], rep["violations"])

            bad = os.path.join(td, "bad.pdf")
            c = canvas.Canvas(bad, pagesize=(pw, ph))
            dr.frame_sheet(c, pw, ph, "结施-01", "测试图", scale="1:120", proj="测试工程", signer="张三")
            dr.txt(c, 5, 5, "出框文字", size=6.0)
            dr.txt(c, 200, 500, "过小标注", size=3.2)
            c.showPage()
            c.save()
            rep = qa.gate(bad, fill_low=0.05, text_low_min=3, sheet={"min_font": 4.5})
            self.assertFalse(rep["ok"])
            checks = [v["check"] for v in rep["violations"]]
            self.assertIn("frame_overflow", checks)
            self.assertIn("font_small", checks)

            bare = os.path.join(td, "bare.pdf")
            c = canvas.Canvas(bare, pagesize=(pw, ph))
            dr.txt(c, 200, 500, "无图签页面", size=8.0)
            c.showPage()
            c.save()
            tb = audit.audit_titleblock(bare)
            self.assertFalse(tb["ok"])
            self.assertIn("图号", tb["missing"])


class TestObjectiveScore(unittest.TestCase):
    def test_empty_dir_scores_zero(self):
        from structcad import score
        with tempfile.TemporaryDirectory() as td:
            rep = score.score_dir(td)
            self.assertEqual(rep["score"], 0.0)
            self.assertEqual(rep["grade"], "D")
            self.assertFalse(rep["pass"])
            self.assertIn("Objective score", score.format_report(rep))

    def test_manifest_provenance_points(self):
        from structcad import provenance, score
        with tempfile.TemporaryDirectory() as td:
            prj = os.path.join(td, "Tower.prj")
            now = time.time()
            for name in ("Tower.prj", "Tower.gsp", "gsgen_120000.cmd"):
                p = os.path.join(td, name)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(name)
                os.utime(p, (now + 1, now + 1))
            for p in provenance.find_outputs(prj):
                with open(p, "w", encoding="utf-8") as f:
                    f.write("out")
                os.utime(p, (now + 1, now + 1))
            man = provenance.create_manifest(prj, since=now, metrics={"summary": {"T1": 1.0}})
            self.assertTrue(man["fresh_ok"])
            rep = score.score_dir(td, manifest=man["manifest_path"])
            self.assertEqual(rep["categories"]["provenance"]["score"], 15.0)
            self.assertEqual(rep["categories"]["completeness"]["score"], 0.0)

    def test_template_pipeline_score_and_cli(self):
        from structcad import score
        with tempfile.TemporaryDirectory() as td:
            tpl = os.path.join(ROOT, "templates", "project")
            env = dict(os.environ)
            env["PYTHONPATH"] = ROOT + os.pathsep + env.get("PYTHONPATH", "")
            r = subprocess.run([sys.executable, os.path.join(tpl, "run_all.py"), "--out", td],
                               cwd=tpl, env=env, capture_output=True, timeout=240)
            self.assertEqual(r.returncode, 0, r.stdout.decode("utf-8", "replace")[-600:])
            rep = score.score_dir(td)
            self.assertGreaterEqual(rep["score"], 75.0, score.format_report(rep))
            self.assertEqual(rep["categories"]["layout"]["score"], 25.0)
            self.assertEqual(rep["categories"]["drawings"]["score"], 15.0)
            self.assertEqual(rep["categories"]["content"]["score"], 15.0)
            self.assertEqual(rep["categories"]["provenance"]["score"], 0.0)
            self.assertEqual(rep["grade"], "B")
            self.assertTrue(rep["pass"])
            md = score.to_markdown(rep)
            self.assertIn("| Category | Score | Max |", md)
            # CLI: JSON report + exit code 0 above threshold, 1 below
            r2 = subprocess.run([sys.executable, "-m", "structcad", "score", td, "--json"],
                                cwd=ROOT, env=env, capture_output=True, timeout=120)
            self.assertEqual(r2.returncode, 0, r2.stderr.decode("utf-8", "replace")[-400:])
            payload = json.loads(r2.stdout.decode("utf-8"))
            self.assertEqual(payload["score"], rep["score"])
            r3 = subprocess.run([sys.executable, "-m", "structcad", "score", td, "--min-score", "95"],
                                cwd=ROOT, env=env, capture_output=True, timeout=120)
            self.assertEqual(r3.returncode, 1)


class TestTemplatePipeline(unittest.TestCase):
    def test_run_all(self):
        with tempfile.TemporaryDirectory() as td:
            tpl = os.path.join(ROOT, "templates", "project")
            env = dict(os.environ)
            env["PYTHONPATH"] = ROOT + os.pathsep + env.get("PYTHONPATH", "")
            r = subprocess.run([sys.executable, os.path.join(tpl, "run_all.py"), "--out", td],
                               cwd=tpl, env=env, capture_output=True, timeout=240)
            out = r.stdout.decode("utf-8", "replace")
            self.assertEqual(r.returncode, 0, out + r.stderr.decode("utf-8", "replace"))
            self.assertIn("QA GATE: PASS", out)
            for fn in ("02_计算书.pdf", "03_基础计算书.pdf", "04_施工图_模板图.pdf",
                       "05_深化设计图_模板图.pdf", "06_思考题解答.pdf"):
                self.assertTrue(os.path.isfile(os.path.join(td, fn)), fn)


if __name__ == "__main__":
    unittest.main()
