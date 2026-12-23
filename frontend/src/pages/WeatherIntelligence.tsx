import { useMemo } from 'react'
import { motion } from 'framer-motion'
import { CloudRain, Droplets, Thermometer, Wind } from 'lucide-react'
import { useApi } from '../lib/api'
import { useSeason } from '../context/SeasonContext'
import Chart from '../components/Chart'
import DataTable from '../components/DataTable'
import { Badge, Card, EmptyState, ErrorState, KpiCard, LoadingState, PageHeader } from '../components/ui'
import { fmtFloat, fmtInt } from '../lib/format'
import type { ApiRow, WeatherOverviewResponse } from '../types/api'

const BAND_ORDER = ['<25C', '25-35C', '35-45C', '45C+']
const BAND_COLOURS = ['#00A8E8', '#F5C400', '#E10600', '#B14AED']

export default function WeatherIntelligence() {
  const { year } = useSeason()
  const weather = useApi<WeatherOverviewResponse>(`/api/weather/overview?year=${year}`, [year])
  const data = weather.data

  const summary = useMemo(() => {
    const rows = (data?.summary_by_race ?? []).filter((row) => Number(row.samples ?? 0) > 0)
    return {
      rows,
      racesWithWeather: rows.length,
      avgTrack: rows.reduce((sum, row) => sum + Number(row.avg_track_temp ?? 0), 0) / Math.max(1, rows.length),
      maxTrack: Math.max(...rows.map((row) => Number(row.max_track_temp ?? -Infinity)), 0),
      rainAffected: rows.filter((row) => Number(row.had_rain) === 1).length,
    }
  }, [data])

  const tempTrace = useMemo(() => {
    const rows: ApiRow[] = summary.rows.map((row) => ({ ...row, race_date: String(row.race_date).slice(0, 10) }))
    return [
      { type: 'scatter', mode: 'lines+markers', name: 'Track °C', x: rows.map((row) => row.race_date), y: rows.map((row) => row.avg_track_temp), line: { color: '#E10600', width: 2 }, marker: { size: 6 } },
      { type: 'scatter', mode: 'lines+markers', name: 'Air °C', x: rows.map((row) => row.race_date), y: rows.map((row) => row.avg_air_temp), line: { color: '#00A8E8', width: 2 }, marker: { size: 6 } },
    ]
  }, [summary.rows])

  const rainTrace = useMemo(() => [{
    type: 'bar',
    x: (data?.rainy_vs_dry ?? []).map((row) => row.condition),
    y: (data?.rainy_vs_dry ?? []).map((row) => row.avg_pit_duration),
    marker: { color: (data?.rainy_vs_dry ?? []).map((row) => row.condition === 'RAIN' ? '#00A8E8' : '#F5C400') },
    text: (data?.rainy_vs_dry ?? []).map((row) => `${fmtFloat(row.avg_pit_duration, 2)}s`),
    textposition: 'outside',
    hovertemplate: '%{x}: %{y}s<extra></extra>',
  }], [data])

  const bandTrace = useMemo(() => {
    const rows = [...(data?.temperature_bands ?? [])].sort((a, b) => BAND_ORDER.indexOf(a.temp_band) - BAND_ORDER.indexOf(b.temp_band))
    return [{
      type: 'bar',
      x: rows.map((row) => row.temp_band),
      y: rows.map((row) => row.avg_pit_duration),
      marker: { color: rows.map((row) => BAND_COLOURS[BAND_ORDER.indexOf(row.temp_band)] ?? '#9CA3AF') },
      hovertemplate: '%{x}: %{y}s<extra></extra>',
    }]
  }, [data])

  const correlationRows = useMemo(() => (data?.pit_correlation ?? []).filter((row) => row.avg_track_temp != null && row.avg_pit_duration != null), [data])
  const correlationTrace = useMemo(() => [{
    type: 'scatter',
    mode: 'markers',
    x: correlationRows.map((row) => row.avg_track_temp),
    y: correlationRows.map((row) => row.avg_pit_duration),
    text: correlationRows.map((row) => row.meeting_name),
    marker: {
      size: correlationRows.map((row) => Math.max(8, Math.min(28, Number(row.pit_stops ?? 10) / 3))),
      color: correlationRows.map((row) => Number(row.had_rain) ? '#00A8E8' : '#F5C400'),
      opacity: 0.85,
    },
    hovertemplate: '%{text}<br>Track %{x}°C · Pit %{y}s<extra></extra>',
  }], [correlationRows])

  if (weather.loading) return <LoadingState label="Loading weather intelligence" />
  if (weather.error) return <ErrorState message={weather.error.message} onRetry={() => window.location.reload()} />
  if (!data) return <EmptyState title="Weather data unavailable" />

  return (
    <div>
      <PageHeader
        eyebrow="Weather Intelligence"
        title="Track Conditions & Pit Performance"
        subtitle="Temperature bands, rainfall and weather correlation across the 2025 season."
        actions={<Badge tone="blue"><CloudRain className="mr-1 h-3.5 w-3.5" /> {summary.racesWithWeather} races with samples</Badge>}
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        <KpiCard label="Races w/ Weather" value={fmtInt(summary.racesWithWeather)} hint="sessions with samples" accent />
        <KpiCard label="Avg Track Temp" value={`${fmtFloat(summary.avgTrack, 1)}°C`} hint="season mean" />
        <KpiCard label="Max Track Temp" value={`${fmtFloat(summary.maxTrack, 1)}°C`} hint="season peak" />
        <KpiCard label="Rain-Affected" value={fmtInt(summary.rainAffected)} hint="races with rain" />
        <KpiCard label="No Data" value={fmtInt(data.coverage.length)} hint="races missing weather" />
      </div>

      {data.coverage.length > 0 && (
        <Card className="mt-6">
          <h3 className="mb-3 font-display text-lg font-bold text-white">Weather Coverage Gaps</h3>
          <DataTable
            rows={data.coverage}
            maxHeight={180}
            columns={[
              { key: 'meeting_name', label: 'Grand Prix' },
              { key: 'circuit', label: 'Circuit' },
              { key: 'race_date', label: 'Date' },
            ]}
          />
        </Card>
      )}

      <div className="mt-6">
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Weather by Race</h2><p className="text-xs text-pit-muted">Average track and air temperatures</p></div><Thermometer className="h-5 w-5 text-pit-accent" /></div>
          {summary.rows.length ? <Chart data={tempTrace} height={360} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, hovermode: 'x unified', yaxis: { title: '°C', gridcolor: '#263244' }, xaxis: { gridcolor: '#263244' } }} /> : <EmptyState title="No weather samples" />}
        </Card>
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-2">
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
          <Card className="h-full">
            <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Rain vs Dry Pit Stops</h2><p className="text-xs text-pit-muted">Average pit duration by condition</p></div><Droplets className="h-5 w-5 text-pit-accent" /></div>
            {data.rainy_vs_dry.length ? <Chart data={rainTrace} height={320} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, yaxis: { title: 'Seconds', gridcolor: '#263244' }, xaxis: { gridcolor: '#263244' } }} /> : <EmptyState title="Insufficient pit/weather overlap" />}
            <div className="mt-4"><DataTable rows={data.rainy_vs_dry} maxHeight={160} columns={[{ key: 'condition', label: 'Condition' }, { key: 'stops', label: 'Stops', align: 'right' }, { key: 'avg_pit_duration', label: 'Avg Pit', align: 'right', render: (row: ApiRow) => `${fmtFloat(row.avg_pit_duration, 3)}s` }, { key: 'fastest_stop', label: 'Fastest', align: 'right', render: (row: ApiRow) => row.fastest_stop == null ? '—' : `${fmtFloat(row.fastest_stop, 3)}s` }]} /></div>
          </Card>
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
          <Card className="h-full">
            <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Track Temperature Bands</h2><p className="text-xs text-pit-muted">Pit duration by temperature bucket</p></div><Wind className="h-5 w-5 text-pit-accent" /></div>
            {data.temperature_bands.length ? <Chart data={bandTrace} height={320} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, yaxis: { title: 'Seconds', gridcolor: '#263244' }, xaxis: { title: 'Avg Track Temp', gridcolor: '#263244' } }} /> : <EmptyState title="No banded data" />}
          </Card>
        </motion.div>
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <Card>
          <div className="mb-4"><h2 className="font-display text-xl font-bold text-white">Weather–Pit Correlation</h2><p className="text-xs text-pit-muted">Average track temp vs average pit duration</p></div>
          {correlationRows.length >= 3 ? (
            <>
              <p className="mb-3 text-xs text-pit-muted">Descriptive correlation only; bubble size represents pit-stop count.</p>
              <Chart data={correlationTrace} height={380} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Avg Track Temp (°C)', gridcolor: '#263244' }, yaxis: { title: 'Avg Pit Duration (s)', gridcolor: '#263244' } }} />
            </>
          ) : <EmptyState title="Not enough overlapping data" message="At least three races need both weather and pit samples." />}
        </Card>
        <Card>
          <div className="mb-4"><h2 className="font-display text-xl font-bold text-white">Per-Race Weather Detail</h2><p className="text-xs text-pit-muted">Session aggregates</p></div>
          <DataTable
            rows={summary.rows}
            maxHeight={500}
            columns={[
              { key: 'meeting_name', label: 'Grand Prix' },
              { key: 'circuit', label: 'Circuit' },
              { key: 'race_date', label: 'Date' },
              { key: 'avg_air_temp', label: 'Air °C', align: 'right', render: (row: ApiRow) => fmtFloat(row.avg_air_temp, 1) },
              { key: 'avg_track_temp', label: 'Track °C', align: 'right', render: (row: ApiRow) => fmtFloat(row.avg_track_temp, 1) },
              { key: 'max_track_temp', label: 'Max °C', align: 'right', render: (row: ApiRow) => fmtFloat(row.max_track_temp, 1) },
              { key: 'avg_humidity', label: 'Humidity', align: 'right', render: (row: ApiRow) => fmtFloat(row.avg_humidity, 1) },
              { key: 'had_rain', label: 'Rain', render: (row: ApiRow) => <Badge tone={Number(row.had_rain) ? 'blue' : 'muted'}>{Number(row.had_rain) ? 'Yes' : 'No'}</Badge> },
            ]}
          />
        </Card>
      </div>
    </div>
  )
}
