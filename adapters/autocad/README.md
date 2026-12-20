# autocad — DWG/DXF 图纸提取适配器

仅依赖三款基础软件中的 **AutoCAD** 与可选 Python 包 `ezdxf`（`pip install -e .[cad]`）。

```
DWG ──(AutoCAD accoreconsole 无头转换)──> DXF ──(ezdxf)──> plan_raw.json
```

## 使用

```bash
python adapters/autocad/dwg_extract.py "附件一：某住宅建筑图.dwg" --out data/plan_raw.json --summary
python adapters/autocad/dwg_extract.py "附件二：地勘剖面图及钻孔柱状图.dwg" --out data/geology_raw.json --summary
```

参数：
- `--dxf`：保留转换后的 DXF 路径（默认与输入同目录）；
- `--acad-home`：AutoCAD 安装目录（默认自动查找 `C:\Program Files\Autodesk\AutoCAD *\accoreconsole.exe`，或环境变量 `AUTOCAD_HOME`）；
- `--summary`：打印图层统计与前 20 条文字。

## 输出 `plan_raw.json`

```json
{
  "original": "…dwg", "source": "…dxf",
  "layers": ["0", "WALL", "AXIS", …],
  "counts": {"WALL": {"LINE": 120, "LWPOLYLINE": 8}},
  "texts": [{"layer": "PUB_TEXT", "text": "客厅", "x": 12345.0, "y": 6789.0, "height": 300.0, "rotation": 0.0}],
  "lines": [{"layer": "AXIS", "x1": 0, "y1": 0, "x2": 12000, "y2": 0}],
  "polylines": [{"layer": "WALL", "closed": true, "points": [[x, y], …]}],
  "circles": [{"layer": "COLUMN", "x": …, "y": …, "r": …}],
  "inserts": [{"layer": "AXIS_BUBBLE", "name": "BUBBLE", "x": …, "y": …}]
}
```

坐标保留图纸原始单位（通常 mm）。AI 代理按 `workflow/01_modeling.md` 把图层映射为轴网/墙/梁/板/房间名，
换算为米后写入 `project.json` / `data/*.json`；**不要**把旧项目的 JSON 直接复制到新项目。
