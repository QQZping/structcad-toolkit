# -*- coding: utf-8 -*-
"""Smoke tests: parser, report builder, audit suite and MCP stdio server.

Run:  python -m unittest discover -s tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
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
            ]
            inp = "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in msgs).encode("utf-8")
            out, err = proc.communicate(inp, timeout=60)
            lines = [json.loads(l) for l in out.decode("utf-8").splitlines() if l.strip()]
            self.assertGreaterEqual(len(lines), 3)
            by_id = {m.get("id"): m for m in lines}
            self.assertIn("result", by_id[1])
            self.assertEqual(by_id[1]["result"]["serverInfo"]["name"], "structcad-toolkit")
            names = [t["name"] for t in by_id[2]["result"]["tools"]]
            self.assertIn("pdf_audit", names)
            self.assertIn("gssap_parse", names)
            res = by_id[3]["result"]
            self.assertFalse(res.get("isError"))
            payload = json.loads(res["content"][0]["text"])
            self.assertTrue(payload["blank"]["ok"])


if __name__ == "__main__":
    unittest.main()
