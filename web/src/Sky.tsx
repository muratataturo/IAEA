import { Gauge, Thermometer } from 'lucide-react'
import type { Translator } from './common'
import { fmt, type Air, type Result } from './model'

// Layered ridges are decorative. The data readout always uses the model.
function mountains(seed: number, y: number) {
  const path = ['M0 220']
  for (let i = 0; i <= 1000; i += 2) {
    const u = i * (0.012 + seed * 0.003) + seed * 17
    let k = 0
    for (let j = 1; j <= 128; j *= 2) k += (Math.sin(u * j + seed * j) * 17) / j ** 0.82
    path.push('L' + i + ' ' + (y + k).toFixed(1))
  }
  return path.join(' ') + ' L1000 220Z'
}
const hills = [mountains(1, 151), mountains(3, 172), mountains(2, 185), mountains(5, 207)]

function Landscape() {
  return (
    <svg viewBox="0 0 1000 220" preserveAspectRatio="none" aria-hidden="true" className="scenery">
      <defs>
        <linearGradient id="sky" x2="0" y2="1">
          <stop stopColor="#166d8c" />
          <stop offset=".59" stopColor="#89c2d7" />
          <stop offset=".74" stopColor="#e0e5d7" />
          <stop offset="1" stopColor="#a2d2de" />
        </linearGradient>
        <linearGradient id="shade">
          <stop stopColor="#092a42" />
          <stop offset=".36" stopColor="#123e56" stopOpacity=".89" />
          <stop offset=".74" stopColor="#17536b" stopOpacity=".1" />
          <stop offset="1" stopColor="#12405a" stopOpacity=".05" />
        </linearGradient>
        <radialGradient id="sun">
          <stop stopColor="#ffe7b3" stopOpacity=".95" />
          <stop offset="1" stopColor="#fff2d6" stopOpacity="0" />
        </radialGradient>
      </defs>
      <path fill="url(#sky)" d="M0 0h1000v220H0z" />
      <ellipse cx="947" cy="145" rx="357" ry="99" fill="url(#sun)" />
      <g fill="#fff" opacity=".27">
        <path d="M398 88q69-2 132-10l183 1-208 8zM752 55l95-9h126l-64 2zM891 128l109-6v7zM290 145l86-15 157 3z" />
      </g>
      {hills.map((d, i) => (
        <path key={i} fill={['#95b5bc', '#749da8', '#537e90', '#31576e'][i]} d={d} />
      ))}
      <path fill="url(#shade)" d="M0 0h1000v220H0z" />
      <g stroke="#f1fcff" opacity=".4" fill="none" strokeWidth=".9">
        <path strokeDasharray="5 7" d="M291 169 Q512 125 976 65" />
        <path d="M957 31h13m-8 13h8m-8 13h8m-13 13h13m-8 13h8m-8 13h8m-13 13h13m-8 13h8m-8 13h8m-13 13h13m-8 13h8m-8 13h8m-13 13h13" />
      </g>
    </svg>
  )
}
export function Sky({ t, air, result }: { t: Translator; air: Air; result?: Result }) {
  const altitude = air.altitude_m
  return (
    <div className={'sky' + (result ? '' : ' high')}>
      <Landscape />
      {result ? (
        <img className="plane" src="./airframe.png" alt="" width="1100" height="792" />
      ) : (
        <div className="orbit" aria-hidden="true">
          <i style={{ top: 90 - (80 * altitude) / 86000 + '%' }} />
        </div>
      )}
      <div className="sky-info">
        <div>
          {result ? <Gauge /> : <Thermometer />}
          {result ? t('真対気速度', 'True airspeed') : t('静温', 'Static temperature')}
        </div>
        <p>
          <strong data-testid="headline">
            {result ? fmt(result.true_airspeed_m_s * 3.6) : fmt(air.temperature_k - 273.15)}
          </strong>{' '}
          {result ? 'km/h' : '°C'}
        </p>
        <div className="subread">
          {result ? (
            <>
              {fmt(result.true_airspeed_m_s)} m/s <i />
              {fmt((result.true_airspeed_m_s * 3600) / 1852)} kt
            </>
          ) : (
            <>{fmt(air.temperature_k, 2)} K</>
          )}
        </div>
      </div>
      <div className="sky-meta">
        {fmt(altitude, 0)} m <span>·</span> {fmt(altitude / 0.3048, 0)} ft
      </div>
    </div>
  )
}
