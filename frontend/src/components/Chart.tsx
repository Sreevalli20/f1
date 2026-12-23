import createPlotlyComponent from 'react-plotly.js/factory'
import Plotly from 'plotly.js-basic-dist-min'
import { cx } from '../lib/utils'

const Plot = createPlotlyComponent(Plotly)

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
  return (
    <div className={cx('min-h-[240px] w-full', className)}>
      <Plot
        data={data}
        layout={chartLayout(layout)}
        config={{ responsive: true, displayModeBar: false, displaylogo: false }}
        useResizeHandler
        style={{ width: '100%', height }}
      />
    </div>
  )
}
