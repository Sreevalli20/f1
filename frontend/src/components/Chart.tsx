import Plotly from 'plotly.js-basic-dist-min'
import { useEffect, useRef } from 'react'
import { cx } from '../lib/utils'

const baseLayout = {
  paper_bgcolor: 'rgba(0,0,0,0)',
  plot_bgcolor: 'rgba(0,0,0,0)',
  font: { color: '#F9FAFB', family: 'Inter, sans-serif' },
  margin: { l: 48, r: 24, t: 42, b: 42 },
  xaxis: { gridcolor: '#263244', zeroline: false },
  yaxis: { gridcolor: '#263244', zeroline: false },
  legend: { orientation: 'h', y: -0.18, font: { color: '#9CA3AF' } },
  hoverlabel: { bgcolor: '#111827', bordercolor: '#E10600', font: { color: '#F9FAFB' } },
}

export function chartLayout(overrides: Record<string, any> = {}) {
  return { ...baseLayout, ...overrides }
}

export default function Chart({
  data,
  layout,
  height = 360,
  className,
}: {
  data: any[]
  layout?: Record<string, any>
  height?: number
  className?: string
}) {
  const ref = useRef<HTMLDivElement>(null)
  const plotted = useRef(false)

  useEffect(() => {
    const element = ref.current
    if (!element) return
    const config = { responsive: true, displayModeBar: false, displaylogo: false }
    if (plotted.current) {
      Plotly.react(element, data, chartLayout(layout), config)
    } else {
      Plotly.newPlot(element, data, chartLayout(layout), config)
      plotted.current = true
    }
  }, [data, layout, height])

  useEffect(() => {
    const element = ref.current
    return () => {
      if (element && plotted.current) Plotly.purge(element)
    }
  }, [])

  return <div ref={ref} className={cx('min-h-[240px] w-full', className)} style={{ height }} />
}
