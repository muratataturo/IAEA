import { lazy, Suspense, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { ExampleLink } from './creative/ExampleLink'
import {
  Sparkles,
  BookOpen,
  ChartSpline,
  Cloud,
  CodeXml,
  FileJson,
  FileSpreadsheet,
  Info,
  PlaneTakeoff,
} from 'lucide-react'
import { clamp, csv, Dialog, download, query, Tools, useLanguage, type Translator } from './common'
import { Lab } from './Lab'
import { Profile, profile } from './Profile'
import {
  buildLink,
  calculate,
  metrics,
  readCase,
  series,
  standard,
  type Case,
  type Metric,
  type Sweep,
} from './model'
import './base.css'
import './style.css'

function Equations({ t, close }: { t: Translator; close: () => void }) {
  return (
    <Dialog title={t('計算モデルと出典', 'Model and sources')} t={t} close={close}>
      <div className="equations">
        <p>
          {t(
            '概念設計・学習用の試算です。飛行計画や機体の安全性評価には使用できません。',
            'For educational, conceptual comparisons only. Do not use for flight planning or safety assessments.',
          )}
        </p>
        <h3>{t('標準大気', 'Standard atmosphere')}</h3>
        <p>
          {t(
            '幾何高度0〜86 kmをジオポテンシャル高度に変換し、7層の気温変化率から気圧・密度・音速を計算します。乾燥空気と一定の分子量を仮定し、粘度はサザーランドの式で求めます。',
            'Geometric heights up to 86 km are converted to geopotential heights. Seven lapse-rate layers, dry air, constant molecular mass and Sutherland viscosity are assumed.',
          )}
        </p>
        <a href="https://ntrs.nasa.gov/citations/19770009539" target="_blank" rel="noreferrer">
          U.S. Standard Atmosphere, 1976 ↗
        </a>
        <h3>{t('定常水平飛行', 'Steady level flight')}</h3>
        <code>
          V = M a　 ·　 q = ρ V² / 2<br />
          AR = b² / S　 ·　 Cʟ = mg / (q S)
          <br />
          Cᴅ = Cᴅ₀ + Cʟ² / (π e AR)
          <br />T = D = q S Cᴅ　 ·　 L/D = mg / D
        </code>
        <p>
          {t(
            '揚力と重量、推力と抗力がそれぞれ釣り合うと仮定します。最小抗力はマッハ0.4〜0.9で求めます。圧縮性、造波抗力、失速や運用限界を考慮していません。',
            'Lift balances weight and thrust balances drag. The minimum covers Mach 0.4–0.9. The model omits compressibility, wave drag, stall and operational limits.',
          )}
        </p>
        <a
          href="https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-coefficient/"
          target="_blank"
          rel="noreferrer"
        >
          NASA Glenn · Drag coefficient ↗
        </a>
        <h3>{t('入力値とデータ', 'Input data')}</h3>
        <p>
          {t(
            'A320とCFM56は2020年のリポジトリ収録例です。初期値の機体質量64,000 kg、エンジン2基、Cᴅ₀ = 0.020、e = 0.82は比較用の仮定です。基準推力は全高度で一定とします。機体の絵は参考図です。',
            'A320 and CFM56 are repository examples from 2020. The initial mass of 64,000 kg, twin engines, Cᴅ₀ = 0.020 and e = 0.82 are illustrative assumptions. Reference thrust is fixed at every altitude. The aircraft image is illustrative.',
          )}
        </p>
        <a
          href="https://github.com/muratataturo/IAEA/tree/master/DataBase"
          target="_blank"
          rel="noreferrer"
        >
          IAEA · CSV ↗
        </a>
      </div>
    </Dialog>
  )
}

function App() {
  const { t, toggle, lang } = useLanguage()
  const [air, changeView] = useState(query.get('view') === 'atmosphere')
  const [c, set] = useState(() => readCase())
  const [base, pin] = useState<Case | null>(() =>
    query.has('base_mach') ? readCase('base_') : null,
  )
  const [axis, vary] = useState<Sweep>(query.get('axis') === 'altitude_m' ? 'altitude_m' : 'mach')
  const [alt, setAlt] = useState(() =>
    Math.round(clamp(Number(query.get('alt') ?? c.altitude_m) || 0, 0, 86000)),
  )
  const [metric, pick] = useState<Metric>(
    () => metrics.find((k) => query.get('metric') === k) ?? 'temperature_k',
  )
  const [help, show] = useState(false)
  function page(value: boolean) {
    if (value && !air) setAlt(c.altitude_m)
    changeView(value)
    window.scrollTo(0, 0)
  }
  const current = () => (air ? [standard(alt)] : [calculate(c), ...(base ? [calculate(base)] : [])])
  const grid = () => {
    if (air) return profile
    const currentRows = series(c, axis)
    if (!base) return currentRows
    const pinned = series(base, axis)
    return currentRows.map((row, i) => ({
      ...row,
      pinned_required_thrust_n: pinned[i].required_thrust_n,
    }))
  }
  const name = air ? 'iaea-atmosphere' : 'iaea-cruise'
  function save(table: ReturnType<typeof current> | ReturnType<typeof grid>, suffix: string) {
    csv([Object.keys(table[0]), ...table.map((row) => Object.values(row))], name + suffix)
  }
  const title = air ? t('標準大気', 'Standard atmosphere') : t('巡航性能', 'Cruise performance')
  return (
    <>
      <header className="top">
        <div className="nav">
          <div className="brand">
            <img src="./icon.svg" alt="" />
            IAEA
          </div>
          <nav aria-label={t('解析の種類', 'Analysis')}>
            <button aria-pressed={!air} onClick={() => page(false)}>
              <PlaneTakeoff />
              {t('巡航性能', 'Cruise')}
            </button>
            <button aria-pressed={air} onClick={() => page(true)}>
              <Cloud />
              {t('標準大気', 'Atmosphere')}
            </button>
            <a
              href={'./?creative=box&lang=' + lang}
              className="creative-link"
              title="Creative Mode"
              aria-label="Creative Mode"
            >
              <Sparkles />
              <span>
                Creative <b>Mode</b>
              </span>
            </a>
            <ExampleLink lang={lang} />
          </nav>
          <Tools
            t={t}
            toggle={toggle}
            repo="IAEA"
            href={() => buildLink(c, lang, base, axis, air, alt, metric)}
            actions={[
              {
                label: t('計算結果  (.csv)', 'Results  (.csv)'),
                icon: <FileSpreadsheet />,
                run: () => save(current(), ''),
              },
              {
                label: t('グラフデータ  (.csv)', 'Chart data  (.csv)'),
                icon: <ChartSpline />,
                run: () => save(grid(), '-' + (air ? 'profile' : axis)),
              },
              {
                label: t('計算結果  (.json)', 'Results  (.json)'),
                icon: <FileJson />,
                run: () =>
                  download(
                    new Blob([JSON.stringify(current(), null, 2)], { type: 'application/json' }),
                    name + '.json',
                  ),
              },
            ]}
          >
            <button
              className="guide"
              aria-label={t('計算モデル', 'Model guide')}
              onClick={() => show(true)}
            >
              <BookOpen />
              <span>{t('計算モデル', 'Model guide')}</span>
            </button>
          </Tools>
        </div>
      </header>
      <main>
        <div className="title">
          <h1>{title}</h1>
          <span>{air ? 'USSA 1976' : t('定常水平飛行', 'Steady level flight')}</span>
        </div>
        {air ? (
          <Profile
            alt={alt}
            t={t}
            metric={metric}
            setAlt={setAlt}
            pick={pick}
            toCruise={() => {
              set({ ...c, altitude_m: alt })
              page(false)
            }}
          />
        ) : (
          <Lab
            t={t}
            lang={lang}
            c={c}
            set={set}
            base={base}
            pin={pin}
            axis={axis}
            vary={vary}
            info={() => show(true)}
            toAir={() => page(true)}
          />
        )}
        <footer>
          <p>
            <Info />
            {t(
              '概念設計・学習用の試算です。実機の運航には使用できません。',
              'Conceptual estimates for learning only. Do not use for flight operations.',
            )}
          </p>
          <a href="https://github.com/muratataturo/IAEA" rel="noreferrer" target="_blank">
            <CodeXml /> GitHub
          </a>
        </footer>
      </main>
      {help && <Equations t={t} close={() => show(false)} />}
    </>
  )
}
const Creative = lazy(() => import('./creative/Workbench'))
createRoot(document.getElementById('root')!).render(
  new URLSearchParams(location.search).has('creative') ? (
    <Suspense
      fallback={
        <div className="cr-start" role="status">
          Creative Mode…
        </div>
      }
    >
      <Creative />
    </Suspense>
  ) : (
    <App />
  ),
)
