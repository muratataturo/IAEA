import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { clamp, type Translator } from './common'
import { fmt } from './model'

type Line = { label: string; values: number[]; color: string; dash?: string }
type ChartProps = {
  label: string
  unit: string
  lo: number
  hi: number
  step: number
  value: number
  change: (n: number) => void
  lines: Line[]
  t: Translator
  zero?: boolean
}

function tickStep(range: number) {
  const unit = 10 ** Math.floor(Math.log10(range / 4))
  return [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((n) => n * unit >= range / 4)! * unit
}

export function Chart({
  label,
  unit,
  lo,
  hi,
  step,
  value,
  change,
  lines,
  t,
  zero = false,
}: ChartProps) {
  const ref = useRef<HTMLDivElement>(null)
  const [width, setWidth] = useState(710)
  const [at, setAt] = useState<number | null>(null)
  const down = useRef(false)
  useEffect(() => {
    const element = ref.current!
    const observer = new ResizeObserver(() => setWidth(element.clientWidth))
    observer.observe(element)
    return () => observer.disconnect()
  }, [])
  const span = hi - lo
  const mach = hi < 1
  const small = width < 490
  const left = small ? 49 : 61,
    right = small ? 18 : 27
  const top = 20,
    floor = small ? 192 : 211,
    height = floor + 44
  const inner = width - left - right
  const all = lines.flatMap((line) => line.values)
  const lower = zero ? 0 : Math.min(...all),
    upper = Math.max(...all)
  const tick = tickStep(Math.max(1e-9, upper - lower))
  const y0 = Math.floor(lower / tick) * tick,
    y1 = Math.ceil(upper / tick) * tick
  const toX = (n: number) => left + (inner * (n - lo)) / span
  const toY = (n: number) => floor - ((n - y0) / (y1 - y0)) * (floor - top)
  const labelX = (n: number) => (mach ? fmt(n, 3) : fmt(n, 0) + ' m')
  const labelY = (n: number) =>
    n < 0.01 && n > 0 ? n.toExponential(2) : fmt(n, n >= 100 ? 1 : n >= 10 ? 2 : 3)
  const path = (values: number[]) =>
    values
      .map(
        (n, i) =>
          (i === 0 ? 'M' : 'L') +
          (left + (inner * i) / (values.length - 1)).toFixed(2) +
          ' ' +
          toY(n).toFixed(2),
      )
      .join(' ')
  function sample(line: Line, n: number) {
    const index = clamp(((n - lo) / span) * (line.values.length - 1), 0, line.values.length - 1)
    const a = Math.floor(index),
      b = Math.ceil(index)
    return line.values[a] + (line.values[b] - line.values[a]) * (index - a)
  }
  const snap = (v: number) => +clamp(Math.round(v / step) * step, lo, hi).toFixed(5)
  function point(e: PointerEvent<HTMLDivElement>) {
    const pos = e.clientX - e.currentTarget.getBoundingClientRect().left - left
    const n = snap(lo + (pos / inner) * span)
    setAt(n)
    if (down.current) change(n)
  }
  function key(e: KeyboardEvent) {
    const inc = step * (e.shiftKey ? 10 : 1)
    let next = value
    switch (e.key) {
      case 'ArrowLeft':
      case 'ArrowDown':
        next -= inc
        break
      case 'ArrowUp':
      case 'ArrowRight':
        next += inc
        break
      case 'Home':
        next = lo
        break
      case 'End':
        next = hi
        break
      default:
        return
    }
    e.preventDefault()
    change(snap(next))
    setAt(null)
  }
  const x = toX(value),
    y = toY(sample(lines[0], value))
  const ticks = mach ? 6 : hi === 15000 ? (small ? 4 : 6) : small ? 5 : 9
  const tickValues = Array.from({ length: ticks }, (_, i) => lo + (i / (ticks - 1)) * span)
  return (
    <>
      <div className="legend">
        {lines.map((line) => (
          <span key={line.label}>
            <i
              style={{ borderColor: line.color, borderTopStyle: line.dash ? 'dashed' : 'solid' }}
            />
            {line.label}
          </span>
        ))}
      </div>
      <div
        ref={ref}
        className="chart"
        aria-label={label}
        role="slider"
        aria-valuemin={lo}
        aria-valuemax={hi}
        aria-valuenow={value}
        aria-valuetext={labelX(value) + ' · ' + labelY(sample(lines[0], value)) + ' ' + unit}
        tabIndex={0}
        onKeyDown={key}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId)
          down.current = true
          point(e)
        }}
        onPointerMove={point}
        onPointerLeave={() => setAt(null)}
        onPointerCancel={() => {
          down.current = false
          setAt(null)
        }}
        onPointerUp={(e) => {
          point(e)
          down.current = false
          if (e.pointerType !== 'mouse') setAt(null)
        }}
      >
        <svg
          viewBox={'0 0 ' + width + ' ' + height}
          width="100%"
          height={height}
          aria-hidden="true"
        >
          <defs>
            <linearGradient id="area" x1="0" x2="0" y1="0" y2="1">
              <stop stopColor="#208e86" stopOpacity=".15" />
              <stop offset="1" stopColor="#208e86" stopOpacity=".015" />
            </linearGradient>
          </defs>
          {Array.from({ length: Math.round((y1 - y0) / tick) + 1 }, (_, i) => y0 + tick * i).map(
            (n) => (
              <g key={n}>
                <line
                  x1={left}
                  x2={width - right}
                  y1={toY(n)}
                  y2={toY(n)}
                  stroke="#e1e8ed"
                  strokeDasharray={n === y0 ? '' : '3 3'}
                />
                <text x={left - 12} y={toY(n) + 4} textAnchor="end">
                  {fmt(n, tick >= 1 && tick % 1 === 0 ? 0 : tick >= 0.1 ? 1 : 3)}
                </text>
              </g>
            ),
          )}
          {tickValues.map((n) => (
            <g key={n}>
              <line x1={toX(n)} x2={toX(n)} y1={floor} y2={floor + 4} stroke="#b6c2cc" />
              <text x={toX(n)} y={floor + 21} textAnchor="middle">
                {mach ? fmt(n, 1) : fmt(n / 1000, Number.isInteger(n / 1000) ? 0 : 1)}
              </text>
            </g>
          ))}
          <text className="axis" x={left + inner / 2} y={height - 1} textAnchor="middle">
            {label}
          </text>
          <path
            d={path(lines[0].values) + ' L' + (width - right) + ' ' + floor + ' H' + left + ' Z'}
            fill="url(#area)"
          />
          {lines.map((line, i) => (
            <path
              key={line.label}
              d={path(line.values)}
              stroke={line.color}
              strokeWidth={i === 0 ? 2.75 : 1.8}
              strokeDasharray={line.dash}
              strokeLinecap="round"
              fill="none"
            />
          ))}
          <line
            x1={x}
            x2={x}
            y1={top}
            y2={floor}
            stroke="#00877d"
            strokeWidth="1.3"
            strokeDasharray="4 4"
          />
          <circle cx={x} cy={y} r="10" fill="#00877d" fillOpacity=".15" />
          <circle cx={x} cy={y} r="5.5" stroke="#fff" strokeWidth="2" fill="#007c74" />
          {at === null ? (
            <g
              transform={
                'translate(' +
                clamp(x, left + 33, width - right - 33) +
                ',' +
                (y < top + 35 ? y + 17 : y - 39) +
                ')'
              }
            >
              <rect x="-33" y="0" width="66" height="24" rx="6" fill="#006f67" />
              <text x="0" y="16" textAnchor="middle" className="selected">
                {mach ? 'M ' + fmt(value, 3) : fmt(value / 1000, 2) + ' km'}
              </text>
            </g>
          ) : (
            <g>
              <line x1={toX(at)} x2={toX(at)} y1={top} y2={floor} stroke="#65798a" />
              {lines.map((line) => (
                <circle
                  key={line.label}
                  cx={toX(at)}
                  cy={toY(sample(line, at))}
                  r="4"
                  stroke="white"
                  strokeWidth="1.5"
                  fill={line.color}
                />
              ))}
            </g>
          )}
        </svg>
        {at !== null && (
          <div
            className="tip"
            style={{
              left: clamp(toX(at) + (at > lo + span / 2 ? -204 : 12), 0, Math.max(0, width - 198)),
            }}
          >
            <b>
              {mach ? 'Mach ' : ''}
              {labelX(at)}
            </b>
            {lines.map((line) => (
              <div key={line.label}>
                <span>{line.label}</span>
                <strong>
                  {labelY(sample(line, at))} {unit}
                </strong>
              </div>
            ))}
            <small>{t('クリックで設定', 'Click to select')}</small>
          </div>
        )}
      </div>
    </>
  )
}
