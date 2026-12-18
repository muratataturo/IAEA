# IAEA · Cruise Performance Lab

[**Creative Mode で性能を比較する**](https://muratataturo.github.io/IAEA/?creative=box&lang=ja) · [巡航性能を試す](https://muratataturo.github.io/IAEA/?lang=ja) · [標準大気](https://muratataturo.github.io/IAEA/?lang=ja&view=atmosphere) · [English app](https://muratataturo.github.io/IAEA/?lang=en) · [Python release](https://github.com/muratataturo/IAEA/releases/latest)

[**全機3D解析を開く**](https://muratataturo.github.io/IAEA/?creative=bwb&lang=ja&show=volume&case=bwb&plot=pressure) · [SU2の圧力で四面体FEMを解く](https://muratataturo.github.io/IAEA/?creative=bwb&lang=ja&show=volume&case=su2&plot=stress) · [12,288案の結果](https://muratataturo.github.io/IAEA/?creative=bwb&lang=ja&show=volume-data) · [NASA CRM 4例](https://muratataturo.github.io/IAEA/?creative=bwb&lang=ja&show=volume&case=crm85m&plot=mach) · [9つの実験](examples/volume/) · [数値解法と検証](VOLUME.md)

[**Examples · Creative Modeで試してほしい5つの設計**](https://muratataturo.github.io/IAEA/examples/?lang=ja) · [設計ファイルと出典](examples/) · [English examples](https://muratataturo.github.io/IAEA/examples/?lang=en)

[**工学解析を開く**](https://muratataturo.github.io/IAEA/?creative=evlift&lang=ja&show=engineering&module=battery&preset=evlift) · [4案の構造比較](https://muratataturo.github.io/IAEA/?creative=box&show=engineering&module=structure&compare=table6&lang=ja) · [5機の解析手順](examples/engineering/) · [計算方法・Python API](ENGINEERING.md) · [全12,288案の工学解析ZIP](https://github.com/muratataturo/IAEA/releases/download/v1.2.0/aircraft-engineering-1.2.0.zip)

[機体データ一覧](https://muratataturo.github.io/IAEA/?creative=box&lang=ja&show=data) · [文献検索](https://muratataturo.github.io/IAEA/?creative=box&lang=ja&show=papers) · [使い方と計算式](CREATIVE.md) · [全件の設計・試算](https://github.com/muratataturo/IAEA/releases/download/v1.1.0/aircraft-atlas-1.1.0.zip) · [全件の3Dモデル](https://github.com/muratataturo/AircraftPlot/releases/download/v1.1.0/aircraft-models-1.1.0.zip)

[![ボックス翼を編集し、翼構造質量と巡航性能を比較する画面](web/public/creative.jpg)](https://muratataturo.github.io/IAEA/?creative=box&lang=ja)

[ボックス翼の600案](https://muratataturo.github.io/IAEA/?creative=box&lang=ja&show=explore)から始めます。翼幅と揚抗比の条件を入れた[4案の比較](https://muratataturo.github.io/IAEA/?creative=box&lang=ja&show=explore&cap=24.05&goal=15)や、[電動垂直離着陸機のホバーと巡航](https://muratataturo.github.io/IAEA/?creative=evlift&lang=ja&show=performance)も試せます。標準の巡航画面から「この条件で自由設計」を押すと入力値と固定した比較条件を引き継ぎます。

公開諸元12,242件、研究例18件、基本形状28件を収録。資料の重複、派生型、試作・計画機を含みます。文献索引の1,304件はDOIと書誌情報で、数値を検討した研究例は別に用意しています。実機の完全な再現、製造、運航、安全判断には使えません。

[Creative Mode in English](https://muratataturo.github.io/IAEA/?creative=box&lang=en) supports parametric concept studies, comparison, and links between the two apps. See the [guide](CREATIVE.md#english-guide) and [data credits](iaea/creative/data/SOURCES.md) for the scope of the models and the licenses of the individual tables.

## 全機3D解析

[![NASA CRM の全幅モデルと計算した変形](web/public/crm.jpg)](https://muratataturo.github.io/IAEA/?creative=bwb&lang=ja&show=volume&case=crm85m&plot=mach)

[NASAの研究形状で遷音速の流れを開く](https://muratataturo.github.io/IAEA/?creative=bwb&lang=ja&show=volume&case=crm85m&plot=mach)と、マッハ数・圧力の断面と3D変形を調べられます。SU2で事前計算した4つの圧力分布から、ブラウザが91,474個の四面体で有限変形を解きます。構成を変えた12条件の風洞比較で、Eulerの抗力係数は実験値より約83〜104%高くなりました。[格子感度・風洞比較・再現手順](examples/volume/crm/)を確認してください。

[4例の計算結果とVTK](https://muratataturo.github.io/IAEA/examples/volume/crm-airframe.zip) · [SU2の流体格子と生データ](https://github.com/muratataturo/IAEA/releases/download/v1.3.0/su2-fitted-1.3.0.zip) · [全設計の低Re CFDと3D FEMの集計](https://github.com/muratataturo/IAEA/releases/download/v1.3.0/aircraft-3d-1.3.0.zip)

[翼胴一体機](https://muratataturo.github.io/IAEA/?creative=bwb&show=volume&case=bwb&lang=ja&plot=pressure)では、圧力・流線・速度断面を確認し、格子分割や迎角を変えて、圧力で生じる変位と応力を比較できます。ほかにも[ボックス翼の除荷](https://muratataturo.github.io/IAEA/?creative=box&show=volume&case=plastic&lang=ja)、[発熱による機体の変形](https://muratataturo.github.io/IAEA/?creative=evlift&show=volume&case=heat&lang=ja)、[STLの読み込み](https://muratataturo.github.io/IAEA/?creative=bwb&show=volume&case=stl&lang=ja)を試せます。

[![翼胴一体機の3次元流れ場、表面圧力と応力の計算画面](web/public/volume.jpg)](https://muratataturo.github.io/IAEA/?creative=bwb&lang=ja&show=volume&case=bwb&plot=pressure)

ブラウザとPythonは共通の計算コードを使います。機体を均質な中実体と仮定し、低レイノルズ数の格子ボルツマン法、有限変形の超弾性、微小ひずみのJ2塑性、定常熱伝導を扱います。SU2の例では外部で計算した非粘性流の圧力を読み込み、構造を解き直します。形状・支持・格子に敏感な教育用の計算です。

[3D FEM and CFD guide](VOLUME.md#english-guide) · [Download nine experiments with results, CSV and VTK](https://muratataturo.github.io/IAEA/examples/volume/volume-examples.zip)

## 工学解析

Creative Mode の **解析** から、[熱解析と熱応力](https://muratataturo.github.io/IAEA/?creative=solar&show=engineering&module=thermal&preset=solar&lang=ja)、[翼の構造解析](https://muratataturo.github.io/IAEA/?creative=bwb&show=engineering&module=structure&preset=bwb&lang=ja)、[弾塑性と除荷](https://muratataturo.github.io/IAEA/?creative=box&show=engineering&module=plasticity&preset=box&lang=ja)、[電池最適化と質量反復](https://muratataturo.github.io/IAEA/?creative=evlift&show=engineering&module=battery&preset=evlift&lang=ja) を試せます。材料・熱・電池の初期値は仮定です。条件を固定して比較し、解析JSONと系列CSVを保存できます。

[![太陽電池機の発熱部と外装を時間別に比較する](web/public/engineering.jpg)](https://muratataturo.github.io/IAEA/?creative=solar&show=engineering&module=thermal&preset=solar&lang=ja)

[Engineering guide](ENGINEERING.md#english-guide) · [Download five worked studies and 600 wing variants](https://muratataturo.github.io/IAEA/examples/engineering/engineering-examples.zip)

## 標準モード

高度、速度、機体質量、主翼形状を変えて、定常水平飛行に必要な推力を比較するツールです。ブラウザではインストール不要です。Python版は標準ライブラリだけで動きます。

[![IAEAの巡航画面。高度10,668 m、マッハ0.82で必要推力を試算](web/public/preview.jpg)](https://muratataturo.github.io/IAEA/)

## 最初の実験

1. [巡航性能](https://muratataturo.github.io/IAEA/?lang=ja)で「現在の条件を固定して比較」を押します。
2. マッハ数を 0.820 から 0.750 に下げます。真対気速度と必要推力の変化を確認できます。
3. グラフをクリックするか、矢印キーで条件を変えます。「この値を使う」は現在の高度でモデル上の抗力が最小になるマッハ数を選びます。
4. 比較表とグラフを確認し、CSVやJSONを書き出します。共有ボタンで、固定した条件を含むURLをコピーできます。

[高度だけを変えた比較例](https://muratataturo.github.io/IAEA/?lang=ja&axis=altitude_m&altitude_m=9500&base_mach=0.82&base_altitude_m=10668) · [高度500 mの大気](https://muratataturo.github.io/IAEA/?lang=ja&view=atmosphere&alt=500)

「主翼」から [AircraftPlot](https://muratataturo.github.io/AircraftPlot/) を開けます。対応範囲では、翼幅と翼面積から翼根弦長を求め、台形翼として近似表示します。3D側からも翼幅と翼面積を渡せます。計算とエクスポートは端末上で行います。共有URLには入力値が含まれます。

## Python 3.11+

Install the versioned wheel or run `python -m pip install .` from a checkout. The import name and command are both `iaea`.

```sh
python -m pip install "iaea-aero[volume] @ https://github.com/muratataturo/IAEA/releases/download/v1.3.0/iaea_aero-1.3.0-py3-none-any.whl"
python -m iaea.creative.volume bwb --mode coupled --grid 24 --vtk airframe
python -m iaea.creative.engineering evlift --fixed-kg 2700 --save engineering.json --csv histories.csv
python -m iaea.creative --find "Cessna 172"
python -m iaea.creative --papers "box wing"
python -m iaea.creative box --explore table6 --batch box.csv
python -m iaea.creative evlift --set minutes=4 --save design.json
iaea atmosphere 0 500 10668 86000 --format csv
iaea cruise --mach 0.75 --mass-kg 64000
iaea sweep --vary altitude_m --samples 101 --format csv > altitude.csv
```

```python
from dataclasses import replace
from iaea import Cruise, atmosphere, evaluate, sweep

case = Cruise.from_catalog("A320", "CFM56")
result = evaluate(case)
print(round(result.required_thrust_n / 1000, 2))  # 39.28 kN
print(atmosphere(500).pressure_pa)  # about 95,461 Pa
best = evaluate(replace(case, mach=result.min_drag_mach))
rows = [point.row() for point in sweep(case, "mach", 51)]
```

The standard CLI emits a JSON array by default. CSV and JSON use the same flat SI column names. A browser comparison exports the current point first and the pinned point second. The chart CSV samples the selected axis. When comparing, its extra `pinned_required_thrust_n` column follows the pinned case along the same axis.

## 標準モードのモデルと適用範囲

**概念設計・学習用の試算です。実機の飛行計画、運航判断、安全性評価には使用できません。**

| 計算 | 範囲と仮定 |
| --- | --- |
| 標準大気 | 幾何高度 0〜86,000 m。ジオポテンシャル高度に変換し、7層の気温変化率で積分。乾燥空気と一定の分子量を仮定 |
| 巡航 | 高度 0〜15,000 m、マッハ 0.4〜0.9。揚力と重量が釣り合い、必要推力は抗力に等しい |
| 抗力 | 零揚力抗力と誘導抗力の和。効果を切り分けるため、係数は一定。圧縮性、造波抗力、失速、運用限界は含まない |
| 推力差 | 1基あたりの固定基準推力 × 基数 − 必要推力。高度・速度に応じたエンジン推力の変化は含まない |

The atmospheric model follows the lower layers of the [U.S. Standard Atmosphere, 1976](https://ntrs.nasa.gov/citations/19770009539) with constant molecular mass, including above 80 km. Sutherland's formula gives dynamic viscosity. The [NASA Glenn drag polar](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-coefficient/) is evaluated with [steady level force balance](https://www.grc.nasa.gov/www/K-12/BGP/smotion.html).

```text
V = Mach × a                     q = ρ V² / 2
AR = b² / S                      CL = m g / (q S)
CD = CD0 + CL² / (π e AR)        D = q S CD
L/D = m g / D                    ΔT = N Tref − D
```

The minimum-drag Mach equates the two drag terms and is clipped to the study interval. It does not optimize range, fuel, cost or operational speed. See [input bounds](iaea/cruise.py).

The [aircraft](DataBase/aircraft.csv) and [engine](DataBase/engine.csv) tables are historical examples from this repository. The repeated A321/A322 and CFM56-A/B entries contain duplicate values. The app uses the A320 and CFM56 rows, assumes 64,000 kg, two engines, CD0 = 0.020 and e = 0.82, and derives AR from span and area. The illustration was rendered by [AircraftPlot](https://github.com/muratataturo/AircraftPlot). It stays fixed while numerical inputs change.

## Development

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install '.[dev]'
python -m pytest
ruff check .
python -m build
cd web
npm ci --ignore-scripts
npm run build
npx playwright install chromium --only-shell
npm test
npm run dev
```

Use Node.js 24 for the web project. The build generates constants from Python and the source CSVs. Browser tests compare exports to independently evaluated Python fixtures, including sea level and the top of the cruise domain. The [workflow](.github/workflows/ci.yml) publishes only `web/dist` after Python and browser checks pass on `master`.

The source checkout retains `physics.Physics`, the design-variable groups and CSV accessors. **Altitude is now always in metres** unless you request `Physics(10.668, unit="km")`. The editor `data_driven.py` requires an explicit directory and both record names. Use a copy of `DataBase`. The legacy Sphinx sources, sketches and prototypes remain under [legacy](legacy) and [PlotTest](PlotTest). The [2020 tree](https://github.com/muratataturo/IAEA/tree/2cf3ad4feed4ced0256f3f04ceb899ee12fa53a3) preserves the original experiments.

[Original code · MIT](LICENSE) · [Data terms](iaea/creative/data/SOURCES.md) · [Report an issue](https://github.com/muratataturo/IAEA/issues)
