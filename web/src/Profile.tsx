import { ArrowUpRight, Cloud, Layers, MoveVertical, RotateCcw } from 'lucide-react'
import { Chart } from './Chart'
import { Field, type Translator } from './common'
import { fmt, metrics, standard, type Air, type Metric } from './model'
import { Sky } from './Sky'
import constants from './generated/constants.json'

function options(t: Translator) {
  return {
    temperature_k: { name: t('気温', 'Temperature'), unit: 'K' },
    pressure_pa: { name: t('気圧', 'Pressure'), unit: 'Pa' },
    density_kg_m3: { name: t('空気密度', 'Air density'), unit: 'kg/m³' },
    sound_speed_m_s: { name: t('音速', 'Speed of sound'), unit: 'm/s' },
  }
}
function pretty(v: number) {
  if (v < 0.01) return v.toExponential(3)
  return fmt(v, v < 10 ? 4 : v > 1000 ? 0 : 2)
}
export function AirTable({
  air,
  t,
  compact = false,
}: {
  air: Air
  t: Translator
  compact?: boolean
}) {
  const fields = options(t)
  return (
    <dl className="readings">
      {metrics.map((key) => (
        <div key={key}>
          <dt>{fields[key].name}</dt>
          <dd data-testid={key}>
            {pretty(air[key])} <small>{fields[key].unit}</small>
          </dd>
        </div>
      ))}
      {!compact && (
        <>
          <div>
            <dt>{t('幾何高度', 'Geometric altitude')}</dt>
            <dd>
              {fmt(air.altitude_m, 0)} <small>m</small>
            </dd>
          </div>
          <div>
            <dt>{t('ジオポテンシャル高度', 'Geopotential height')}</dt>
            <dd>
              {fmt(air.geopotential_m)} <small>m</small>
            </dd>
          </div>
          <div>
            <dt>{t('粘性係数', 'Dynamic viscosity')}</dt>
            <dd>
              {pretty(air.dynamic_viscosity_pa_s)} <small>Pa·s</small>
            </dd>
          </div>
          <div>
            <dt>{t('動粘性係数', 'Kinematic viscosity')}</dt>
            <dd>
              {pretty(air.kinematic_viscosity_m2_s)} <small>m²/s</small>
            </dd>
          </div>
        </>
      )}
    </dl>
  )
}

export const profile = Array.from({ length: 861 }, (_, i) => standard(i * 100))
type Props = {
  alt: number
  setAlt: (alt: number) => void
  metric: Metric
  pick: (m: Metric) => void
  t: Translator
  toCruise: () => void
}
export function Profile({ alt, setAlt, metric, pick, t, toCruise }: Props) {
  const air = standard(alt)
  const fields = options(t)
  const current = fields[metric]
  return (
    <div className="layout">
      <aside className="card adjustments">
        <div className="panel-head">
          <h2>
            <MoveVertical />
            {t('高度の指定', 'Altitude')}
          </h2>
          <button className="textbutton" onClick={() => setAlt(0)}>
            <RotateCcw />
            {t('海面', 'Sea level')}
          </button>
        </div>
        <Field
          name="height"
          label={t('幾何高度', 'Geometric altitude')}
          t={t}
          unit="m"
          min={0}
          max={86000}
          step={1}
          digits={0}
          value={alt}
          onChange={setAlt}
        />
        <div className="levels">
          <h3>
            <Layers />
            {t('大気の層', 'Atmospheric layers')}
          </h3>
          <p>
            {t(
              'ジオポテンシャル高度と気温の変化率',
              'Geopotential height and temperature gradient',
            )}
          </p>
          {constants.layers.map(([top, rate], i) => {
            const low = constants.layers[i - 1]?.[0] ?? 0
            return (
              <button
                key={top}
                aria-pressed={air.geopotential_m >= low && (air.geopotential_m < top || i === 6)}
                onClick={() =>
                  setAlt(Math.ceil((low * constants.radius) / (constants.radius - low)))
                }
              >
                <span>
                  {low / 1000} – {top / 1000} km
                </span>
                <span>{fmt(rate * 1000, 1)} K/km</span>
              </button>
            )
          })}
        </div>
        {alt <= 15000 ? (
          <button className="compare-toggle" onClick={toCruise}>
            {t('この高度で巡航計算', 'Use in cruise analysis')}
            <ArrowUpRight />
          </button>
        ) : (
          <p>{t('巡航計算の高度範囲は0〜15,000 mです。', 'Cruise analysis covers 0–15,000 m.')}</p>
        )}
      </aside>
      <div className="results">
        <section className="card overview">
          <Sky t={t} air={air} />
          <AirTable t={t} air={air} />
        </section>
        <section className="card chart-panel">
          <div className="panel-head">
            <h2>
              <Cloud />
              {t('高度分布', 'Altitude profile')} <small>{current.unit}</small>
            </h2>
            <select
              aria-label={t('表示項目', 'Profile metric')}
              value={metric}
              onChange={(e) => pick(e.target.value as Metric)}
            >
              {metrics.map((m) => (
                <option key={m} value={m}>
                  {fields[m].name}
                </option>
              ))}
            </select>
          </div>
          <Chart
            t={t}
            label={t('幾何高度  (km)', 'Geometric altitude (km)')}
            unit={current.unit}
            lo={0}
            hi={86000}
            step={1}
            value={alt}
            change={setAlt}
            lines={[
              {
                label: current.name,
                color: '#00766c',
                values: profile.map((point) => point[metric]),
              },
            ]}
          />
          <p className="note">
            {t(
              'グラフの点は100 m間隔の補間値です。上の表には選択した高度での計算値を表示します。',
              'The chart interpolates at 100 m spacing. The table evaluates the exact selected altitude.',
            )}
          </p>
        </section>
      </div>
    </div>
  )
}
