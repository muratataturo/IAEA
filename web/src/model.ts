import data from './generated/constants.json'
import { clamp, query, type Translator } from './common'

export const { initial, limits } = data
export type Case = typeof initial
export type Key = keyof Case
export const keys = Object.keys(initial) as Key[]
export type Sweep = 'mach' | 'altitude_m'
export type Metric = 'temperature_k' | 'pressure_pa' | 'density_kg_m3' | 'sound_speed_m_s'
export const metrics: Metric[] = [
  'temperature_k',
  'pressure_pa',
  'density_kg_m3',
  'sound_speed_m_s',
]
export const fmt = (x: number, digits = 1) =>
  x.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })
export const signed = (x: number, digits = 1) => (x > 0 ? '+' : '') + fmt(x, digits)

export function standard(altitude_m: number) {
  const { radius, gravity, gamma, gas, layers } = data
  const h = (radius * altitude_m) / (radius + altitude_m)
  let t = 288.15,
    p = 101325,
    base = 0
  for (const [top, rate] of layers) {
    const dh = (top === layers.at(-1)![0] ? h : Math.min(h, top)) - base
    const end = t + dh * rate
    p *= rate ? (end / t) ** (-gravity / (gas * rate)) : Math.exp((-gravity * dh) / (gas * t))
    t = end
    base = top
    if (h <= top) break
  }
  const rho = p / (gas * t),
    mu = (1.458e-6 * t ** 1.5) / (t + 110.4)
  return {
    altitude_m,
    geopotential_m: h,
    temperature_k: t,
    pressure_pa: p,
    density_kg_m3: rho,
    sound_speed_m_s: Math.sqrt(gamma * gas * t),
    dynamic_viscosity_pa_s: mu,
    kinematic_viscosity_m2_s: mu / rho,
  }
}
export type Air = ReturnType<typeof standard>
export function calculate(c: Case) {
  const air = standard(c.altitude_m)
  const speed = c.mach * air.sound_speed_m_s
  const q = (air.density_kg_m3 * speed ** 2) / 2
  const ar = c.span_m ** 2 / c.area_m2
  const k = 1 / (Math.PI * c.efficiency * ar)
  const weight = c.mass_kg * data.gravity
  const cl = weight / (q * c.area_m2)
  const cdi = k * cl ** 2
  const d0 = q * c.area_m2 * c.cd0,
    di = q * c.area_m2 * cdi
  const drag = d0 + di,
    ref = c.thrust_n * c.engines
  const minimum = clamp(c.mach * (di / d0) ** 0.25, limits.mach[0], limits.mach[1])
  return {
    ...c,
    ...air,
    true_airspeed_m_s: speed,
    dynamic_pressure_pa: q,
    aspect_ratio: ar,
    lift_coefficient: cl,
    drag_coefficient: c.cd0 + cdi,
    zero_lift_drag_n: d0,
    induced_drag_n: di,
    required_thrust_n: drag,
    reference_thrust_n: ref,
    thrust_difference_n: ref - drag,
    lift_to_drag: weight / drag,
    min_drag_mach: minimum,
  }
}
export type Result = ReturnType<typeof calculate>
export function series(c: Case, axis: Sweep) {
  const [lo, hi] = limits[axis]
  return Array.from({ length: 101 }, (_, i) =>
    calculate({ ...c, [axis]: lo + ((hi - lo) * i) / 100 }),
  )
}

export function controls(t: Translator) {
  return {
    altitude_m: { label: t('飛行高度', 'Altitude'), unit: 'm', step: 1, digits: 0 },
    mach: { label: t('マッハ数', 'Mach number'), unit: '', step: 0.001, digits: 3 },
    mass_kg: { label: t('機体質量', 'Aircraft mass'), unit: 'kg', step: 1, digits: 0 },
    area_m2: { label: t('主翼面積', 'Wing area'), unit: 'm²', step: 0.01, digits: 2 },
    span_m: { label: t('翼幅', 'Wingspan'), unit: 'm', step: 0.1, digits: 1 },
    cd0: {
      label: t('零揚力抗力係数', 'Zero-lift drag coefficient'),
      unit: '',
      step: 0.0001,
      digits: 4,
    },
    efficiency: {
      label: t('オズワルド効率係数', 'Oswald efficiency'),
      unit: '',
      step: 0.01,
      digits: 2,
    },
    thrust_n: {
      label: t('基準推力  /  1基', 'Reference per engine'),
      unit: 'N',
      step: 1,
      digits: 0,
    },
    engines: { label: t('エンジン数', 'Engine count'), unit: t('基', ''), step: 1, digits: 0 },
  }
}

export function readCase(prefix = '') {
  const values = { ...initial },
    spec = controls((ja) => ja)
  for (const key of keys) {
    const v = query.get(prefix + key),
      [lo, hi] = limits[key]
    if (v?.trim() && Number.isFinite(Number(v)))
      values[key] = Number(clamp(Number(v), lo, hi).toFixed(spec[key].digits))
  }
  return values
}

export function buildLink(
  c: Case,
  lang: string,
  baseline: Case | null,
  axis: Sweep,
  atmosphere: boolean,
  height: number,
  metric: Metric,
) {
  const url = new URL(location.pathname, location.origin)
  url.searchParams.set('lang', lang)
  for (const key of keys) {
    if (c[key] !== initial[key]) url.searchParams.set(key, String(c[key]))
    if (baseline) url.searchParams.set('base_' + key, String(baseline[key]))
  }
  if (query.get('source') === 'a320_dist') url.searchParams.set('source', 'a320_dist')
  if (axis !== 'mach') url.searchParams.set('axis', axis)
  if (atmosphere) {
    url.searchParams.set('view', 'atmosphere')
    url.searchParams.set('alt', String(height))
    url.searchParams.set('metric', metric)
  }
  return url.href
}
export function aircraftLink(c: Case, lang: string) {
  const url = new URL('https://muratataturo.github.io/AircraftPlot/')
  const root = (2 * c.area_m2) / c.span_m - 1
  const matches = c.span_m >= 26 && c.span_m <= 52 && root >= 3.8 && root <= 8
  url.searchParams.set('lang', lang)
  url.searchParams.set('model', query.get('source') === 'a320_dist' ? 'a320_dist' : 'a320')
  if (matches) {
    url.searchParams.set('span', String(c.span_m))
    url.searchParams.set('root', root.toFixed(2))
    url.searchParams.set('paint', 'teal')
  }
  return { url: url.href, matches }
}
