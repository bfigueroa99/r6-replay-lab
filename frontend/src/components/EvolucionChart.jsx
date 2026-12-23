import React from 'react'
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { conTendencia, valorTooltip } from '../tendenciaPorPartida.js'

const AXIS = { stroke: '#8b98a9', fontSize: 11 }
const TOOLTIP = {
  contentStyle: { background: '#171e29', border: '1px solid #263041', borderRadius: 8 },
  labelStyle: { color: '#8b98a9' },
}

/** El punto de una partida. El cuadrado separa dos metricas sin depender del color. */
const punto = (metrica) => ({ cx, cy, index }) => {
  const key = `${metrica.key}-${index}`
  if (cx == null || cy == null) return <g key={key} />
  const comun = { fill: metrica.color, fillOpacity: 0.45 }
  return metrica.punto === 'cuadrado' ? (
    <rect key={key} {...comun} x={cx - 2} y={cy - 2} width={4} height={4} />
  ) : (
    <circle key={key} {...comun} cx={cx} cy={cy} r={2} />
  )
}

/** Cierra la linea en la ultima partida: con diez justas la tendencia es un solo valor y no habria trazo. */
const cierre = (metrica, ultimo) => ({ cx, cy, index }) =>
  index === ultimo && cx != null && cy != null ? (
    <circle key={index} cx={cx} cy={cy} r={4} fill={metrica.color} />
  ) : (
    <g key={index} />
  )

/**
 * El grafico por partida del Resumen y de Tendencias, en su propio archivo.
 *
 * Vive aparte para que `recharts` no entre en el bundle inicial: son casi 400 kB
 * y el Resumen se ve completo sin el. Lo carga con `React.lazy`, asi que la
 * libreria llega despues de que la pagina ya se pinto.
 *
 * `metricas`: `{key, name, color, eje: 'izq' | 'der', digitos, dash, punto}`. La
 * del eje derecho va punteada, y la leyenda dice cual es cual.
 */
export default function EvolucionChart({ series, metricas }) {
  const tendencia = conTendencia(series)
  const linea = (metrica) => ({
    yAxisId: metrica.eje,
    name: metrica.name,
    stroke: metrica.color,
    strokeWidth: 2,
    strokeDasharray: metrica.dash,
  })
  return (
    <div style={{ height: 240 }}>
      <ResponsiveContainer>
        <LineChart data={series} margin={{ top: 6, right: 12, bottom: 0, left: -18 }}>
          <CartesianGrid stroke="#263041" strokeDasharray="3 3" />
          <XAxis dataKey="n" {...AXIS} />
          <YAxis yAxisId="izq" domain={[0, 100]} {...AXIS} />
          <YAxis yAxisId="der" orientation="right" domain={[0, 'auto']} {...AXIS} />
          <Tooltip
            {...TOOLTIP}
            labelFormatter={(n) => series[n - 1]?.label || ''}
            formatter={(_, name, { payload }) => [
              valorTooltip(payload, metricas.find((m) => m.name === name), tendencia),
              name,
            ]}
          />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          {tendencia
            ? metricas.map((metrica) => (
                <Line
                  {...linea(metrica)}
                  key={`${metrica.key}-partida`}
                  dataKey={metrica.key}
                  strokeWidth={0}
                  dot={punto(metrica)}
                  activeDot={false}
                  legendType="none"
                  isAnimationActive={false}
                />
              ))
            : null}
          {metricas.map((metrica) => (
            <Line
              {...linea(metrica)}
              key={metrica.key}
              dataKey={tendencia ? `trend.${metrica.key}` : metrica.key}
              // el tooltip sale de los puntos: las primeras partidas no tienen
              // tendencia y recharts deja en blanco una fila sin valor
              tooltipType={tendencia ? 'none' : undefined}
              // recta entre ventanas: la curva dibujaria subidas que no estan en los datos
              type={tendencia ? 'linear' : 'monotone'}
              dot={tendencia ? cierre(metrica, series.length - 1) : false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
