"""Assemble two independent, deterministic release archives. No downloads needed."""

import argparse
import csv
import io
import json
from collections import Counter
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from iaea.creative import DATA, catalog
from iaea.creative.__main__ import batch, report, spreadsheet
from iaea.creative.glb import glb

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.1.0"


def write(z, name, source):
    p = ZipInfo(name, (2026, 12, 18, 0, 0, 0))
    p.compress_type = ZIP_DEFLATED
    p.external_attr = 0o100644 << 16
    z.writestr(p, source, compresslevel=6)


def table(fields, rows):
    s = io.StringIO(newline="")
    w = csv.writer(s)
    w.writerow(fields)
    w.writerows([[spreadsheet(v) for v in r] for r in rows])
    return s.getvalue().encode("utf-8-sig")


def landing(rows, suffix):
    data = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (
        """<!doctype html><html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aircraft Atlas · Creative Mode</title>
<style>
*{box-sizing:border-box}body{background:#f5f8fb;color:#162d46;font:15px/1.5 system-ui;margin:0 auto;padding:2em 5vw;max-width:1100px}
h1{font-size:26px;margin:0}p,small{color:#475c73}a{color:#005d71;font-weight:600}input,select,button{font:inherit;color:inherit;padding:.5em;border:1px solid #bdccd6;background:white;border-radius:8px;max-width:100%}
input{flex:1 1 12em}section{display:flex;gap:10px;align-items:center;flex-wrap:wrap}button{cursor:pointer}button:disabled{opacity:.5}article{display:flex;align-items:center;flex-wrap:wrap;gap:10px 18px;border-bottom:1px solid #ced9e1;padding:13px 8px}
article div{flex:1 1 280px;overflow-wrap:anywhere}article small{display:block}#items{margin:12px 0;background:white;padding:0 10px;border-radius:10px}b{color:#163355}
</style>
<h1>Aircraft Atlas · Creative Mode</h1>
<p>概念設計の一覧です。公開諸元と仮定を使った試算で、実機の再現や運航には使えません。<br>
Illustrative concepts. Estimates include assumptions. Never use for operations or manufacturing.</p>
<p>機体名か型式で検索し、ファイルは展開してから開いてください。IAEAとAircraftPlotはオンラインで開きます。<br>
Extract the archive before opening files. IAEA and AircraftPlot links open online.</p>
<section><input id="q" type="search" aria-label="Search" placeholder="機体・型式・ID  /  Search">
<select id="group" aria-label="Source"><option value="">すべて / All sources</option></select>
<b id="count"></b></section><div id="items"></div><section>
<button id="prev">前へ / Previous</button><span id="page"></span><button id="next">次へ / Next</button>
<a href="SOURCES.md">資料と利用条件 / Sources</a></section>
<script>
const rows="""
        + data
        + """
const kind='"""
        + suffix
        + """'
const el=id=>document.getElementById(id)
let page=0
for(const value of new Set(rows.map(row=>row[2])))el("group").add(new Option(value,value))
function link(label,href){const a=document.createElement('a');a.href=href;a.textContent=label;return a}
function draw(){
 const q=el('q').value.toLowerCase().replace(/[^\\p{L}\\p{N}]/gu,'')
 const group=el('group').value
 const selected=rows.filter(r=>(!group||r[2]===group)&&r.join(' ').toLowerCase().replace(/[^\\p{L}\\p{N}]/gu,'').includes(q))
 const total=Math.max(1,Math.ceil(selected.length/40))
 page=Math.max(0,Math.min(total-1,page))
 el('items').replaceChildren()
 for(const [id,name,source,layout,tag,ja] of selected.slice(page*40,page*40+40)){
  const row=document.createElement('article'),info=document.createElement('div'),label=document.createElement('b'),meta=document.createElement('small')
  label.textContent=name+(tag?' · '+tag:'')
  meta.textContent=[ja,source,layout,id].filter(Boolean).join(' · ')
  info.append(label,meta)
  row.append(info,link(kind.toUpperCase(),(kind==='json'?'designs':'models')+'/'+id+'.'+kind))
  for(const app of ['IAEA','AircraftPlot'])row.append(link(app,'https://muratataturo.github.io/'+app+'/?creative='+encodeURIComponent(id)+'&lang=ja'))
  el('items').append(row)
 }
 el('count').textContent=selected.length.toLocaleString()+' / '+rows.length.toLocaleString()
 el('prev').disabled=page===0;el('next').disabled=page===total-1
 el('page').textContent=(page+1)+' / '+total
}
el('prev').onclick=()=>{page--;draw();scrollTo(0,0)}
el('next').onclick=()=>{page++;draw();scrollTo(0,0)}
for(const k of ['q','group'])el(k).oninput=()=>{page=0;draw()}
draw()
</script></html>"""
    )


def guide(stats, suffix):
    details = (
        """Open designs/ID.json with either Creative Mode app. Each file includes the source facts, editable inputs and recalculated results. scenarios.csv contains all records. literature.csv contains DOI metadata. Files under source/ include the conversion tools, editable tables and notices.

各アプリの「設計JSONを開く」で designs/ID.json を選択できます。scenarios.csv には全件を収録。literature.csv は独立した文献索引です。"""
        if suffix == "json"
        else """Open models/ID.glb with a glTF 2 viewer. Y is up, scale is metres, and each component has a name. The models are visual sketches with open and overlapping surfaces. They are unsuitable for manufacturing, CFD or structural analysis.

models/ID.glb はメートル単位、Y上向きのカラー3D概念形状です。部品の交差や開いた面を含みます。製造、流体・構造の数値解析には使えません。"""
    )
    return f"""# Aircraft Atlas {VERSION}

See [the design guide](source/CREATIVE.md) for assumptions and examples. The bundled Python source can recreate both archives from the source directory with `python -m scripts.build_atlas out` using Python 3.11 or later.

Extract first, then open index.html in a browser. Search by name or ID. The local index works offline. Web editor and reference links require an internet connection. The apps, Python distributions and source code are available from https://github.com/muratataturo/IAEA and https://github.com/muratataturo/AircraftPlot.

ZIPを展開し index.html をブラウザで開くと、機体名やIDでオフライン検索できます。Webアプリと原資料へのリンクにはインターネット接続が必要です。

{details}

## Coverage

{sum(stats.values()):,} scenarios including research exercises and original templates. Counts are by source record, including duplicates across sources, variants, historical and proposed types. Layouts are classified heuristically. No claim of exhaustive coverage or exact geometry.

{", ".join(f"{key} {value:,}" for key, value in stats.items())}

件数は資料単位で、派生型、別資料での重複、計画案、研究例、自由設計用の初期案を含みます。資料値はSIへの換算を含みます。分類は推定、欠測値は仮定です。実機の正確な設計、飛行計画、運航、製造、安全性の評価には使えません。

## Fields

- index.csv maps every ID to a relative file, source, coverage, calculation regime and web links.
- source_ columns are reported or unit-converted quantities. reported_ columns are comparison targets in the literature, including calibrated cases.
- omitted lists selected field/reason codes for exclusions, explained in SOURCES.md. The reference link points to the original record or data collection.
- scenario_ columns define a conceptual scenario. These include assumptions such as 85% maximum mass (or more if the empty/maximum midpoint is greater) when gross mass is unknown. Some dimensions are for drawing only.
- estimate_ columns come from the simplified equations. Empty results mean missing or inapplicable. A model returning a number does not establish feasibility, safety or actual performance.
- Units are SI unless specified. Mass is kg, speed m/s, drag N, q Pa, angles degrees. The km, range and glideKm fields are km. The minutes field is in min, sun in h, pack in Wh/kg, load in W. Suffixes Kw, Kwh, Kn refer to kW, kWh, kN. Disk loading and wing loading use kg/m².
- Keep SOURCES.md and licenses with all exports. The archiving software is MIT. Individual data collections retain their respective licenses and attribution requirements.

Concept comparison and education only. No claim of airworthiness or fitness for flight planning, safety decisions, operational use or manufacture.
"""


def archive(output, suffix):
    what = "atlas" if suffix == "json" else "models"
    dest = output / f"aircraft-{what}-{VERSION}.zip"
    rows = []
    details = []
    counts = Counter()
    keys = list(catalog())
    folder = "designs" if suffix == "json" else "models"
    with ZipFile(dest, "w") as z:
        for i, k in enumerate(keys):
            r = catalog()[k]
            item = report(k)
            counts[r["origin"]] += 1
            f = f"{folder}/{k}.{suffix}"
            if suffix == "json":
                payload = json.dumps(item, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
            else:
                payload = glb(item["design"], item["paint"], item["name"], item["source"])
            write(z, f, payload)
            info = [
                k,
                r["name"],
                r["origin"],
                r["layout"],
                r.get("variant") or r.get("code", ""),
                r.get("ja", ""),
            ]
            rows.append(info)
            details.append(
                [
                    *info,
                    f,
                    item["source"],
                    item["coverage"],
                    item["regime"],
                    item["omitted"],
                    *(
                        f"https://muratataturo.github.io/{app}/?creative={k}"
                        for app in ["IAEA", "AircraftPlot"]
                    ),
                ]
            )
            if (i + 1) % 1000 == 0:
                print(what, i + 1, flush=True)
        if suffix == "json":
            target = io.StringIO(newline="")
            batch(target, cases=((k, None) for k in keys))
            write(z, "scenarios.csv", target.getvalue().encode("utf-8-sig"))
            papers = json.loads((DATA / "papers.json").read_text(encoding="utf8"))
            write(
                z,
                "literature.csv",
                table(["doi", "title", "year", "suggested_layout", "surname", "venue"], papers),
            )
        for f in sorted(DATA.glob("*.json")):
            write(z, "source/iaea/creative/data/" + f.name, f.read_bytes())
        for f in sorted(DATA.parent.glob("*.py")):
            write(z, "source/iaea/creative/" + f.name, f.read_bytes())
        write(z, "source/scripts/build_atlas.py", Path(__file__).read_bytes())
        for name in ("LICENSE", "CREATIVE.md"):
            write(z, "source/" + name, (ROOT / name).read_bytes())
        for f in sorted((ROOT / "scripts/sources").iterdir()):
            if f.is_file() and f.suffix in (".zip", ".xlsx", ".py", ".md"):
                write(z, "source/scripts/sources/" + f.name, f.read_bytes())
        for name in ("GPL-3.0.txt", "FAST-LICENSE.txt", "SOURCES.md"):
            write(z, name, (DATA / name).read_bytes())
            write(z, "source/iaea/creative/data/" + name, (DATA / name).read_bytes())
        write(z, "LICENSE", (ROOT / "LICENSE").read_bytes())
        write(z, "README.md", guide(counts, suffix))
        write(
            z,
            "index.csv",
            table(
                [
                    "id",
                    "name",
                    "origin",
                    "layout",
                    "variant_or_code",
                    "ja",
                    "file",
                    "reference",
                    "coverage",
                    "regime",
                    "omitted",
                    "analysis",
                    "studio",
                ],
                details,
            ),
        )
        write(z, "index.html", landing(rows, suffix))
    print(dest.name, len(rows), dest.stat().st_size, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=["json", "glb"])
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for ext in ["json", "glb"]:
        if not args.only or args.only == ext:
            archive(args.output, ext)


if __name__ == "__main__":
    main()
