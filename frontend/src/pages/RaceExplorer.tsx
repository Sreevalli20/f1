import { useMemo } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ChevronLeft, ChevronRight, CloudRain, Flag, Fuel, Timer, Users } from 'lucide-react'
import { useApi } from '../lib/api'
import { useSeason } from '../context/SeasonContext'
import Chart from '../components/Chart'
import DataTable from '../components/DataTable'
import { Badge, Button, Card, EmptyState, ErrorState, KpiCard, LoadingState, PageHeader, Select } from '../components/ui'
import { fmtDate, fmtFloat, fmtGap, fmtInt, fmtPosition, statusLabel, teamColour, tyreColour } from '../lib/format'
import type { ApiRow, RaceListResponse } from '../types/api'

interface RaceDetail extends ApiRow {}
interface ResultsResponse { results: ApiRow[] }
interface StopsResponse { pit_stops: ApiRow[] }
interface StintsResponse { stints: ApiRow[] }
interface WeatherSamplesResponse { samples: ApiRow[] }

function RaceSelector({ races, selected, onChange }: { races: ApiRow[]; selected: number | null; onChange: (key: number) => void }) {
  const index = races.findIndex((race) => race.session_key === selected)
  const prev = index > 0 ? races[index - 1] : null
  const next = index >= 0 && index < races.length - 1 ? races[index + 1] : null
  return (
    <div className="glass-card flex flex-col gap-3 p-4 lg:flex-row lg:items-center">
      <Button variant="secondary" disabled={!prev} onClick={() => prev && onChange(prev.session_key)}><ChevronLeft className="h-4 w-4" /> Prev</Button>
      <div className="min-w-0 flex-1">
        <label className="mb-1 block text-[10px] font-bold uppercase tracking-[0.22em] text-pit-muted">Grand Prix</label>
        <Select value={selected ?? ''} onChange={(event) => onChange(Number(event.target.value))}>
          {races.map((race) => (
            <option key={race.session_key} value={race.session_key}>
              {race.race_date} — {race.meeting_name} ({race.location})
            </option>
          ))}
        </Select>
      </div>
      <Button variant="secondary" disabled={!next} onClick={() => next && onChange(next.session_key)}>Next <ChevronRight className="h-4 w-4" /></Button>
    </div>
  )
}

export default function RaceExplorer() {
  const { sessionKey } = useParams()
  const navigate = useNavigate()
  const { year } = useSeason()
  const races = useApi<RaceListResponse>(`/api/races?year=${year}`, [year])
  const raceRows = races.data?.races ?? []
  const selected = useMemo(() => {
    const param = Number(sessionKey)
    if (raceRows.some((race) => race.session_key === param)) return param
    return raceRows[0]?.session_key ?? null
  }, [raceRows, sessionKey])

  const detail = useApi<RaceDetail>(selected ? `/api/races/${selected}` : null, [selected])
  const results = useApi<ResultsResponse>(selected ? `/api/races/${selected}/results` : null, [selected])
  const stops = useApi<StopsResponse>(selected ? `/api/races/${selected}/pit-stops` : null, [selected])
  const stints = useApi<StintsResponse>(selected ? `/api/races/${selected}/stints` : null, [selected])
  const weather = useApi<WeatherSamplesResponse>(selected ? `/api/races/${selected}/weather` : null, [selected])

  const stintChart = useMemo(() => {
    const rows = stints.data?.stints ?? []
    const traces = rows
      .filter((row) => row.lap_start != null && row.lap_end != null)
      .map((row) => ({
        type: 'bar',
        orientation: 'h',
        x: [Math.max(1, Number(row.lap_end) - Number(row.lap_start) + 1)],
        y: [row.driver ?? `#${row.driver_number}`],
        base: [Math.max(0, Number(row.lap_start) - 1)],
        marker: { color: tyreColour(row.compound) },
        showlegend: false,
        hovertemplate: `${row.driver}<br>${String(row.compound ?? 'UNKNOWN').toUpperCase()}<br>Laps ${row.lap_start}–${row.lap_end}<br>Stint ${row.stint_number}<extra></extra>`,
      }))
    const compounds = [...new Set(rows.map((row) => String(row.compound ?? 'UNKNOWN').toUpperCase()))].sort()
    return { traces, compounds }
  }, [stints.data])

  const weatherChart = useMemo(() => {
    const rows = weather.data?.samples ?? []
    if (!rows.length) return []
    return [
      { type: 'scatter', mode: 'lines', name: 'Track °C', x: rows.map((r) => r.sample_date), y: rows.map((r) => r.track_temperature), line: { color: '#E10600', width: 2 } },
      { type: 'scatter', mode: 'lines', name: 'Air °C', x: rows.map((r) => r.sample_date), y: rows.map((r) => r.air_temperature), line: { color: '#00A8E8', width: 2 } },
      { type: 'scatter', mode: 'lines', name: 'Rainfall ×10', x: rows.map((r) => r.sample_date), y: rows.map((r) => Number(r.rainfall ?? 0) * 10), line: { color: '#00A651', width: 2 } },
    ]
  }, [weather.data])

  if (races.loading) return <LoadingState label="Loading race calendar" />
  if (races.error) return <ErrorState message={races.error.message} onRetry={() => window.location.reload()} />
  if (!raceRows.length) return <EmptyState title="No races found" message="The selected season has no race sessions in the database." />

  const race = detail.data
  const resultRows = results.data?.results ?? []
  const stopRows = stops.data?.pit_stops ?? []
  const stintRows = stints.data?.stints ?? []
  const weatherRows = weather.data?.samples ?? []
  const loadingDetails = detail.loading || results.loading || stops.loading || stints.loading

  return (
    <div>
      <PageHeader
        eyebrow="Race Explorer"
        title="Race Control Archive"
        subtitle="Classification, tyre stints, pit stops and session weather for every Grand Prix."
        actions={<Badge tone="blue"><Flag className="mr-1 h-3.5 w-3.5" /> {raceRows.length} races</Badge>}
      />

      <RaceSelector races={raceRows} selected={selected} onChange={(key) => navigate(`/races/${key}`)} />

      {loadingDetails && <div className="mt-6"><LoadingState label="Loading race telemetry records" /></div>}
      {detail.error && <div className="mt-6"><ErrorState message={detail.error.message} /></div>}

      {!loadingDetails && race && (
        <>
          <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <KpiCard label="Circuit" value={race.circuit ?? '—'} hint={race.location ?? ''} accent />
            <KpiCard label="Location" value={race.location ?? '—'} hint={race.country_name ?? ''} />
            <KpiCard label="Classified" value={fmtInt(resultRows.length)} hint="race results" />
            <KpiCard label="Race Date" value={fmtDate(race.date_start)} hint={race.session_name ?? 'Race'} />
          </motion.div>

          <div className="mt-6 grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
            <Card>
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="font-display text-xl font-bold text-white">Classification</h2>
                  <p className="text-xs text-pit-muted">{race.meeting_name}</p>
                </div>
                <Users className="h-5 w-5 text-pit-accent" />
              </div>
              <DataTable
                rows={resultRows}
                maxHeight={460}
                columns={[
                  { key: 'pos', label: 'Pos', render: (row) => fmtPosition(row.position) },
                  { key: 'driver', label: 'Driver', render: (row) => <span className="font-semibold">{row.driver}</span> },
                  { key: 'team_name', label: 'Team', render: (row) => <span className="inline-flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-sm" style={{ background: teamColour(row.team_colour) }} />{row.team_name}</span> },
                  { key: 'number_of_laps', label: 'Laps', align: 'right', render: (row) => fmtInt(row.number_of_laps) },
                  { key: 'gap', label: 'Gap', align: 'right', render: (row) => fmtGap(row.gap_to_leader) },
                  { key: 'status', label: 'Status', render: (row) => <Badge tone={statusLabel(row) === 'FIN' ? 'green' : 'red'}>{statusLabel(row)}</Badge> },
                  { key: 'points', label: 'Pts', align: 'right', render: (row) => fmtFloat(row.points, 1) },
                ]}
              />
            </Card>

            <Card>
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="font-display text-xl font-bold text-white">Race Facts</h2>
                  <p className="text-xs text-pit-muted">Stops and stint coverage</p>
                </div>
                <Fuel className="h-5 w-5 text-pit-accent" />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <KpiCard label="Pit Stops" value={fmtInt(stopRows.length)} hint="records" />
                <KpiCard label="Stints" value={fmtInt(stintRows.length)} hint="tyre runs" />
                <KpiCard label="Drivers" value={fmtInt(new Set(stintRows.map((row) => row.driver_number)).size)} hint="with stint data" />
                <KpiCard label="Weather Samples" value={fmtInt(weatherRows.length)} hint={weatherRows.length ? 'recorded' : 'unavailable'} />
              </div>
              <div className="mt-4 flex flex-wrap gap-2">
                {stintChart.compounds.map((compound) => (
                  <span key={compound} className="inline-flex items-center gap-2 rounded-full border border-pit-border bg-white/5 px-3 py-1 text-xs text-pit-muted">
                    <span className="h-2.5 w-2.5 rounded-full" style={{ background: tyreColour(compound) }} /> {compound}
                  </span>
                ))}
              </div>
            </Card>
          </div>

          <div className="mt-6">
            <Card>
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="font-display text-xl font-bold text-white">Tyre Strategy Timeline</h2>
                  <p className="text-xs text-pit-muted">Lap ranges by driver and compound</p>
                </div>
                <Timer className="h-5 w-5 text-pit-accent" />
              </div>
              {stintRows.length ? (
                <Chart
                  data={stintChart.traces}
                  height={Math.max(430, new Set(stintRows.map((row) => row.driver)).size * 32)}
                  layout={{
                    barmode: 'overlay',
                    showlegend: false,
                    xaxis: { title: 'Lap', gridcolor: '#263244' },
                    yaxis: { gridcolor: '#263244', autorange: 'reversed', type: 'category' },
                    title: { text: ' ', font: { color: '#F9FAFB' } },
                  }}
                />
              ) : <EmptyState title="No stint data" message="This session has no tyre stint records." />}
            </Card>
          </div>

          <div className="mt-6 grid gap-6 xl:grid-cols-2">
            <Card>
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="font-display text-xl font-bold text-white">Pit Stops</h2>
                  <p className="text-xs text-pit-muted">Recorded stop durations</p>
                </div>
                <Flag className="h-5 w-5 text-pit-accent" />
              </div>
              <DataTable
                rows={stopRows}
                maxHeight={420}
                columns={[
                  { key: 'driver', label: 'Driver' },
                  { key: 'team_name', label: 'Team' },
                  { key: 'position', label: 'Pos', align: 'right', render: (row) => fmtPosition(row.position) },
                  { key: 'lap_number', label: 'Lap', align: 'right' },
                  { key: 'pit_duration', label: 'Pit', align: 'right', render: (row) => row.pit_duration == null ? '—' : `${fmtFloat(row.pit_duration, 3)}s` },
                  { key: 'stop_duration', label: 'Stop', align: 'right', render: (row) => row.stop_duration == null ? '—' : `${fmtFloat(row.stop_duration, 3)}s` },
                  { key: 'lane_duration', label: 'Lane', align: 'right', render: (row) => row.lane_duration == null ? '—' : `${fmtFloat(row.lane_duration, 3)}s` },
                ]}
              />
            </Card>

            <Card>
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <h2 className="font-display text-xl font-bold text-white">Weather</h2>
                  <p className="text-xs text-pit-muted">Session samples</p>
                </div>
                <CloudRain className="h-5 w-5 text-pit-accent" />
              </div>
              {weatherRows.length ? (
                <>
                  <div className="mb-4 grid grid-cols-3 gap-3">
                    <KpiCard label="Samples" value={fmtInt(weatherRows.length)} />
                    <KpiCard label="Track °C" value={fmtFloat(weatherRows[weatherRows.length - 1]?.track_temperature, 1)} />
                    <KpiCard label="Air °C" value={fmtFloat(weatherRows[weatherRows.length - 1]?.air_temperature, 1)} />
                  </div>
                  <Chart data={weatherChart} height={280} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, hovermode: 'x unified', yaxis: { title: 'Value', gridcolor: '#263244' }, xaxis: { gridcolor: '#263244' } }} />
                </>
              ) : <EmptyState title="Weather unavailable" message="No weather samples were recorded for this session." />}
            </Card>
          </div>
        </>
      )}
    </div>
  )
}
