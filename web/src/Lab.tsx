import {
  Activity,
  ArrowDownToLine,
  ArrowUpRight,
  ChevronDown,
  CircleHelp,
  Cloud,
  Equal,
  FlaskConical,
  MoveUpRight,
  Pin,
  PinOff,
  Plane,
  RotateCcw,
  SlidersHorizontal,
  Sparkles,
  Wind,
} from 'lucide-react'
import { transfer } from './creative/transfer'
import { Chart } from './Chart'
import { Field, type Translator } from './common'
import {
  aircraftLink,
  calculate,
  controls,
  fmt,
  initial,
  limits,
  series,
  signed,
  type Case,
  type Key,
  type Result,
  type Sweep,
} from './model'
import { Sky } from './Sky'
import { AirTable } from './Profile'

interface Props {
  c: Case
  set: (value: Case) => void
  lang: string
  t: Translator
  axis: Sweep
  vary: (axis: Sweep) => void
  base: Case | null
  pin: (value: Case | null) => void
  info: () => void
  toAir: () => void
}

export function Lab({ c, set, lang, t, axis, vary, base, pin, info, toAir }: Props) {
  const result = calculate(c)
  const reference = base ? calculate(base) : null
  const field = controls(t)
  const data = series(c, axis)
  const line = (key: keyof Result) => data.map((r) => r[key] / 1000)
  const lines = [
    { label: t('必要推力', 'Required'), values: line('required_thrust_n'), color: '#00766c' },
    {
      label: t('零揚力抗力', 'Zero-lift drag'),
      values: line('zero_lift_drag_n'),
      color: '#557cce',
    },
    { label: t('誘導抗力', 'Induced drag'), values: line('induced_drag_n'), color: '#c77934' },
    {
      label: t('基準推力', 'Reference'),
      values: line('reference_thrust_n'),
      color: '#778b9f',
      dash: '6 5',
    },
  ]
  if (base)
    lines.push({
      label: t('比較時の必要推力', 'Pinned drag'),
      values: series(base, axis).map((r) => r.required_thrust_n / 1000),
      color: '#a665b3',
      dash: '2 4',
    })
  function input(key: Key) {
    const [min, max] = limits[key]
    return (
      <Field
        key={key}
        name={key}
        t={t}
        {...field[key]}
        value={c[key]}
        min={min}
        max={max}
        onChange={(value) => set({ ...c, [key]: value })}
      />
    )
  }
  const plot = aircraftLink(c, lang)
  const inputs = (a: Case) => ({
    mass: a.mass_kg,
    area: a.area_m2,
    span: a.span_m,
    speed: calculate(a).true_airspeed_m_s,
    alt: a.altitude_m,
    engines: a.engines,
    e: a.efficiency,
    cd0: a.cd0,
  })
  const extend = transfer(lang, 'jet', inputs(c), base ? inputs(base) : undefined)
  const mach = axis === 'mach'
  const best = calculate({ ...c, mach: +result.min_drag_mach.toFixed(3) })
  const stats = [
    {
      name: t('必要推力', 'Required thrust'),
      key: 'required_thrust_n',
      unit: 'kN',
      scale: 1000,
      Icon: MoveUpRight,
    },
    { name: t('揚抗比', 'Lift / drag'), key: 'lift_to_drag', unit: '', scale: 1, Icon: Equal },
    {
      name: t('動圧', 'Dynamic pressure'),
      key: 'dynamic_pressure_pa',
      unit: 'kPa',
      scale: 1000,
      Icon: Wind,
    },
    {
      name: t('基準推力との差', 'Thrust difference'),
      key: 'thrust_difference_n',
      unit: 'kN',
      scale: 1000,
      Icon: Activity,
    },
  ] as const
  const customized = Object.entries(c).some(([key, v]) => v !== initial[key as Key])
  return (
    <div className="layout">
      <aside className="card adjustments">
        <div className="panel-head">
          <h2>
            <SlidersHorizontal />
            {t('飛行条件', 'Flight conditions')}
          </h2>
          <button className="textbutton" onClick={() => set({ ...initial })}>
            <RotateCcw />
            {t('リセット', 'Reset')}
          </button>
        </div>
        <div className="asset">
          <div className="jet-icon">
            <Plane />
          </div>
          <div>
            <strong>{customized ? t('カスタム条件', 'Custom case') : 'A320 · CFM56'}</strong>
            <small>
              {t('参照データ', 'Reference')} · {customized ? 'A320 / CFM56' : 'IAEA CSV'}
            </small>
          </div>
        </div>
        <div className="primary-fields">
          {input('altitude_m')}
          {input('mach')}
          {input('mass_kg')}
        </div>
        <button
          className={'compare-toggle' + (base ? ' comparing' : '')}
          aria-pressed={!!base}
          onClick={() => pin(base ? null : { ...c })}
        >
          {base ? <PinOff /> : <Pin />}
          {base
            ? t('比較を終了', 'Clear comparison')
            : t('現在の条件を固定して比較', 'Pin for comparison')}
        </button>
        {base && (
          <p className="pinned" role="status">
            {t('固定値', 'Pinned')} · {fmt(base.altitude_m, 0)} m · M {fmt(base.mach, 3)} ·{' '}
            {fmt(base.mass_kg, 0)} kg
          </p>
        )}
        <details open>
          <summary>
            {t('主翼', 'Wing geometry')}
            <ChevronDown />
          </summary>
          {input('span_m')}
          {input('area_m2')}
          <a className="cross" target="_blank" rel="noreferrer" href={plot.url}>
            {plot.matches
              ? t('この翼をAircraftPlotで見る', 'View wing in AircraftPlot')
              : t('AircraftPlotを開く', 'Open AircraftPlot')}
            <ArrowUpRight />
          </a>
          <a href={extend} className="creative-extend" target="_blank" rel="noreferrer">
            <Sparkles />
            {t('この条件で自由設計', 'Use this case in Creative Mode')}
            <ArrowUpRight />
          </a>
        </details>
        <details>
          <summary>
            {t('エンジン', 'Engines')}
            <ChevronDown />
          </summary>
          {input('thrust_n')}
          {input('engines')}
          <p>
            {t('全基の基準推力', 'Total reference thrust')} ·{' '}
            {fmt(result.reference_thrust_n / 1000)} kN
          </p>
        </details>
        <details>
          <summary>
            {t('抗力モデル', 'Drag model')}
            <ChevronDown />
          </summary>
          {input('cd0')}
          {input('efficiency')}
          <p>
            {t(
              '係数は計算範囲で一定と仮定します。',
              'Coefficients are held constant throughout the sweep.',
            )}
          </p>
        </details>
        <button className="method-link" onClick={info}>
          <CircleHelp />
          {t('計算式と仮定を確認', 'Equations and assumptions')}
        </button>
      </aside>
      <div className="results">
        <section className="card overview" aria-label={t('巡航性能の概算', 'Cruise estimates')}>
          <Sky t={t} air={result} result={result} />
          <div className="stats">
            {stats.map(({ key, name, unit, scale, Icon }) => {
              const value = result[key] / scale,
                showSign = key === 'thrust_difference_n'
              return (
                <div key={key}>
                  <span>
                    <Icon />
                    {name}
                  </span>
                  <strong
                    className={showSign ? (value < 0 ? 'negative' : 'positive') : ''}
                    data-testid={key}
                  >
                    {showSign ? signed(value, 2) : fmt(value, 2)} <small>{unit}</small>
                  </strong>
                  {reference && (
                    <em>
                      Δ {signed(value - reference[key] / scale, 2)} {unit}
                    </em>
                  )}
                </div>
              )
            })}
          </div>
        </section>
        <section className="card chart-panel">
          <div className="panel-head">
            <h2>
              {t('必要推力の変化', 'Thrust required')} <small>kN</small>
            </h2>
            <div className="segmented">
              <button aria-pressed={mach} onClick={() => vary('mach')}>
                {t('マッハ数', 'Mach')}
              </button>
              <button aria-pressed={!mach} onClick={() => vary('altitude_m')}>
                {t('高度', 'Altitude')}
              </button>
            </div>
          </div>
          <Chart
            t={t}
            label={mach ? t('マッハ数', 'Mach number') : t('高度  (km)', 'Altitude (km)')}
            unit="kN"
            lo={limits[axis][0]}
            hi={limits[axis][1]}
            step={field[axis].step}
            value={c[axis]}
            change={(v) => set({ ...c, [axis]: v })}
            lines={lines}
          />
          <div className="minimum">
            <span>
              <ArrowDownToLine />
              {t('現在高度での最小抗力', 'Min. drag at this altitude')}{' '}
              <b>
                M {fmt(best.mach, 3)} · {fmt(best.required_thrust_n / 1000, 2)} kN
              </b>
            </span>
            <button
              onClick={() => {
                vary('mach')
                set({ ...c, mach: best.mach })
              }}
            >
              {t('この値を使う', 'Apply Mach')}
              <ArrowUpRight />
            </button>
          </div>
        </section>
        {reference && (
          <Comparison
            current={result}
            base={reference}
            t={t}
            restore={() => base && set({ ...base })}
          />
        )}
        <section className="card lower">
          <div className="panel-head">
            <h2>
              <Cloud />
              {t('現在高度の大気', 'Ambient conditions')}
            </h2>
            <button className="textbutton" onClick={toAir}>
              {t('標準大気を開く', 'Explore atmosphere')}
              <ArrowUpRight />
            </button>
          </div>
          <AirTable air={result} t={t} compact />
        </section>
        <section className="card lower">
          <div className="panel-head">
            <h2>
              <FlaskConical />
              {t('空力係数と推力', 'Aerodynamics and thrust')}
            </h2>
          </div>
          <dl className="readings">
            <div>
              <dt>{t('揚力係数', 'Lift coefficient')} Cʟ</dt>
              <dd>{fmt(result.lift_coefficient, 4)}</dd>
            </div>
            <div>
              <dt>{t('抗力係数', 'Drag coefficient')} Cᴅ</dt>
              <dd>{fmt(result.drag_coefficient, 4)}</dd>
            </div>
            <div>
              <dt>{t('アスペクト比', 'Aspect ratio')}</dt>
              <dd>{fmt(result.aspect_ratio, 2)}</dd>
            </div>
            <div>
              <dt>{t('基準推力', 'Reference thrust')}</dt>
              <dd>
                {fmt(result.reference_thrust_n / 1000, 2)} <small>kN</small>
              </dd>
            </div>
          </dl>
          <p className="note">
            {t(
              '基準推力との差は、固定した基準推力から必要推力を引いた値です。エンジン性能の高度・速度による変化は含みません。',
              'The difference subtracts drag from a fixed thrust reference. Engine thrust variation with altitude and speed is excluded.',
            )}
          </p>
        </section>
      </div>
    </div>
  )
}

function Comparison({
  base,
  current,
  t,
  restore,
}: {
  base: Result
  current: Result
  t: Translator
  restore: () => void
}) {
  const rows: Array<[keyof Result, string, string, number, number]> = [
    ['altitude_m', t('飛行高度', 'Altitude'), 'm', 1, 0],
    ['mach', t('マッハ数', 'Mach'), '', 1, 3],
    ['mass_kg', t('機体質量', 'Mass'), 'kg', 1, 0],
    ['span_m', t('翼幅', 'Wingspan'), 'm', 1, 1],
    ['area_m2', t('主翼面積', 'Wing area'), 'm²', 1, 2],
    ['engines', t('エンジン数', 'Engines'), '', 1, 0],
    ['thrust_n', t('基準推力 / 基', 'Thrust / engine'), 'kN', 1000, 2],
    ['efficiency', t('効率係数', 'Efficiency'), '', 1, 2],
    ['cd0', 'CD₀', '', 1, 4],
    ['true_airspeed_m_s', t('真対気速度', 'Airspeed'), 'km/h', 1 / 3.6, 1],
    ['lift_to_drag', t('揚抗比', 'Lift / drag'), '', 1, 2],
    ['required_thrust_n', t('必要推力', 'Required thrust'), 'kN', 1000, 2],
    ['thrust_difference_n', t('推力差', 'Thrust difference'), 'kN', 1000, 2],
  ]
  return (
    <section className="card comparison">
      <div className="panel-head">
        <h2>{t('条件比較', 'Case comparison')}</h2>
        <button className="textbutton" onClick={restore}>
          <RotateCcw />
          {t('固定値に戻す', 'Restore pinned')}
        </button>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{t('項目', 'Metric')}</th>
              <th>{t('固定値', 'Pinned')}</th>
              <th>{t('現在', 'Current')}</th>
              <th>{t('差分', 'Delta')}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([key, label, unit, scale, d]) => (
              <tr key={key}>
                <th scope="row">
                  {label} <small>{unit}</small>
                </th>
                <td>{fmt(base[key] / scale, d)}</td>
                <td>{fmt(current[key] / scale, d)}</td>
                <td>{signed((current[key] - base[key]) / scale, d)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
