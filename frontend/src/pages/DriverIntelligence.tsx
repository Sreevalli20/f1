import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowLeft, Gauge, Medal, Trophy, Users } from 'lucide-react'
import { useApi } from '../lib/api'
import { useSeason } from '../context/SeasonContext'
import Chart from '../components/Chart'
import DataTable from '../components/DataTable'
import { Badge, Card, EmptyState, ErrorState, Input, KpiCard, LoadingState, PageHeader, Select } from '../components/ui'
import { fmtFloat, fmtInt, fmtPosition, statusLabel, teamColour } from '../lib/format'
import type { ApiRow, DriverDetailResponse, DriverListResponse } from '../types/api'

function useDebounced<T>(value: T, delay = 220): T {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const timer = window.setTimeout(() => setDebounced(value), delay)
    return () => window.clearTimeout(timer)
  }, [value, delay])
  return debounced
}

export default function DriverIntelligence() {
  const { driverNumber } = useParams()
  const navigate = useNavigate()
  const { year } = useSeason()
  const [search, setSearch] = useState('')
  const [team, setTeam] = useState('')
  const debouncedSearch = useDebounced(search)

  const params = new URLSearchParams({ year: String(year) })
  if (debouncedSearch) params.set('q', debouncedSearch)
  if (team) params.set('team', team)
  const list = useApi<DriverListResponse>(`/api/drivers?${params.toString()}`, [year, debouncedSearch, team])
  const detail = useApi<DriverDetailResponse>(driverNumber ? `/api/drivers/${driverNumber}?year=${year}` : null, [driverNumber, year])

  const drivers = list.data?.drivers ?? []
  const teams = useMemo(() => [...new Set(drivers.map((row) => row.team_name).filter(Boolean))].sort(), [drivers])
  const profile = detail.data?.profile
  const driverMeta = detail.data?.driver
  const results = detail.data?.results ?? []
  const transitions = detail.data?.team_transitions ?? []
  const pointsByRace = detail.data?.points_by_race ?? []

  const positionTrend = useMemo(() => {
    const rows = results.filter((row) => row.position != null)
    if (!rows.length) return []
    const max = Math.max(...rows.map((row) => Number(row.position)))
    return [{
      type: 'scatter',
      mode: 'lines+markers',
      x: rows.map((row) => row.race_date),
      y: rows.map((row) => max - Number(row.position) + 1),
      line: { color: '#E10600', width: 2 },
      marker: { size: 7, color: '#E10600' },
      hovertemplate: '%{x}<br>Relative finish %{y}<extra></extra>',
    }]
  }, [results])

  const pointsTrend = useMemo(() => {
    if (!pointsByRace.length) return []
    return [{
      type: 'bar',
      x: pointsByRace.map((row) => row.date_start?.slice?.(0, 10) ?? row.date_start),
      y: pointsByRace.map((row) => row.points ?? 0),
      marker: { color: '#00A8E8' },
      hovertemplate: '%{x}<br>%{y} pts<extra></extra>',
    }]
  }, [pointsByRace])

  return (
    <div>
      <PageHeader
        eyebrow="Driver Intelligence"
        title="Driver Profiles"
        subtitle="Season totals, race-by-race results, team transitions and finishing trends."
        actions={<Badge tone="green"><Users className="mr-1 h-3.5 w-3.5" /> {drivers.length} drivers</Badge>}
      />

      <div className="grid gap-6 xl:grid-cols-[340px_1fr]">
        <Card className="xl:sticky xl:top-24 xl:self-start">
          <div className="mb-4 space-y-3">
            <Input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search driver, acronym or team" />
            <Select value={team} onChange={(event) => setTeam(event.target.value)}>
              <option value="">All constructors</option>
              {teams.map((item) => <option key={item} value={item}>{item}</option>)}
            </Select>
          </div>
          {list.loading && <LoadingState label="Loading drivers" />}
          {list.error && <ErrorState message={list.error.message} />}
          {!list.loading && !list.error && (
            <div className="max-h-[620px] space-y-2 overflow-auto pr-1">
              {drivers.map((driver: ApiRow) => {
                const active = Number(driverNumber) === Number(driver.driver_number)
                return (
                  <button
                    key={`${driver.driver_number}-${driver.full_name}`}
                    onClick={() => navigate(`/drivers/${driver.driver_number}`)}
                    className={`w-full rounded-xl border p-3 text-left transition ${active ? 'border-pit-accent/70 bg-pit-accent/10' : 'border-pit-border bg-white/[0.03] hover:border-pit-accent/40 hover:bg-white/[0.06]'}`}
                  >
                    <div className="flex items-center justify-between gap-3">
                      <div className="min-w-0">
                        <div className="truncate text-sm font-bold text-white">{driver.full_name}</div>
                        <div className="mt-1 flex items-center gap-2 text-xs text-pit-muted">
                          <span className="rounded bg-white/10 px-1.5 py-0.5">#{driver.driver_number}</span>
                          <span className="truncate">{driver.team_name}</span>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="font-display text-lg font-bold text-pit-accent">{fmtFloat(driver.points, 1)}</div>
                        <div className="text-[10px] uppercase tracking-wide text-pit-muted">pts</div>
                      </div>
                    </div>
                  </button>
                )
              })}
              {!drivers.length && <EmptyState title="No drivers match" message="Adjust the search or constructor filter." />}
            </div>
          )}
        </Card>

        <div>
          {!driverNumber && (
            <Card>
              <EmptyState title="Select a driver" message="Choose a driver from the roster to inspect their season intelligence." />
            </Card>
          )}
          {driverNumber && detail.loading && <LoadingState label="Loading driver intelligence" />}
          {driverNumber && detail.error && <ErrorState message={detail.error.message} onRetry={() => window.location.reload()} />}
          {driverNumber && detail.data && (
            <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
              <Card className="overflow-hidden">
                <div className="flex flex-col gap-5 border-b border-pit-border pb-5 md:flex-row md:items-center">
                  <div className="flex h-20 w-20 items-center justify-center rounded-2xl border border-pit-accent/50 bg-gradient-to-br from-pit-accent to-red-950 font-display text-3xl font-bold text-white shadow-glow">
                    {driverMeta?.driver_number ?? '—'}
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="font-display text-3xl font-bold text-white">{driverMeta?.full_name ?? detail.data.driver?.full_name}</h2>
                      <Badge tone="red">{driverMeta?.team_name ?? detail.data.driver?.team_name}</Badge>
                    </div>
                    <p className="mt-1 text-sm text-pit-muted">
                      {driverMeta?.name_acronym ?? detail.data.driver?.name_acronym} · {driverMeta?.country_code ?? detail.data.driver?.country_code ?? 'OpenF1 roster'}
                    </p>
                  </div>
                  <Link to="/drivers" className="inline-flex items-center gap-2 text-sm font-semibold text-pit-muted hover:text-white"><ArrowLeft className="h-4 w-4" /> Back to roster</Link>
                </div>
                <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-6">
                  <KpiCard label="Races" value={fmtInt(profile?.races)} />
                  <KpiCard label="Wins" value={fmtInt(profile?.wins)} accent />
                  <KpiCard label="Podiums" value={fmtInt(profile?.podiums)} />
                  <KpiCard label="Points" value={fmtFloat(profile?.points, 1)} />
                  <KpiCard label="Avg Finish" value={fmtFloat(profile?.avg_position, 2)} />
                  <KpiCard label="DNFs" value={fmtInt(profile?.dnfs)} />
                </div>
              </Card>

              {transitions.length > 0 && (
                <Card>
                  <h3 className="mb-4 font-display text-xl font-bold text-white">Team Transitions</h3>
                  <DataTable
                    rows={transitions}
                    maxHeight={180}
                    columns={[
                      { key: 'driver', label: 'Driver' },
                      { key: 'previous_team', label: 'From' },
                      { key: 'new_team', label: 'To' },
                      { key: 'changed_from_race', label: 'Changed At' },
                    ]}
                  />
                </Card>
              )}

              <div className="grid gap-6 xl:grid-cols-2">
                <Card>
                  <div className="mb-4 flex items-center gap-2"><Gauge className="h-5 w-5 text-pit-accent" /><h3 className="font-display text-xl font-bold text-white">Finishing Trend</h3></div>
                  {positionTrend.length ? <Chart data={positionTrend} height={280} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, yaxis: { title: 'Relative finish', gridcolor: '#263244' }, xaxis: { gridcolor: '#263244' } }} /> : <EmptyState title="No classified finishes" />}
                </Card>
                <Card>
                  <div className="mb-4 flex items-center gap-2"><Medal className="h-5 w-5 text-pit-accent" /><h3 className="font-display text-xl font-bold text-white">Points by Race</h3></div>
                  {pointsTrend.length ? <Chart data={pointsTrend} height={280} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, yaxis: { title: 'Points', gridcolor: '#263244' }, xaxis: { gridcolor: '#263244' } }} /> : <EmptyState title="No points data" />}
                </Card>
              </div>

              <Card>
                <div className="mb-4 flex items-center justify-between">
                  <div>
                    <h3 className="font-display text-xl font-bold text-white">Race-by-Race Results</h3>
                    <p className="text-xs text-pit-muted">Verified classification history</p>
                  </div>
                  <Trophy className="h-5 w-5 text-pit-accent" />
                </div>
                <DataTable
                  rows={results}
                  maxHeight={520}
                  columns={[
                    { key: 'race_date', label: 'Date' },
                    { key: 'meeting_name', label: 'Grand Prix' },
                    { key: 'circuit', label: 'Circuit' },
                    { key: 'team_name', label: 'Team', render: (row) => <span className="inline-flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-sm" style={{ background: teamColour(row.team_colour) }} />{row.team_name}</span> },
                    { key: 'pos', label: 'Pos', render: (row) => fmtPosition(row.position) },
                    { key: 'points', label: 'Pts', align: 'right', render: (row) => fmtFloat(row.points, 1) },
                    { key: 'number_of_laps', label: 'Laps', align: 'right', render: (row) => fmtInt(row.number_of_laps) },
                    { key: 'status', label: 'Status', render: (row) => <Badge tone={statusLabel(row) === 'FIN' ? 'green' : 'red'}>{statusLabel(row)}</Badge> },
                  ]}
                />
              </Card>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  )
}
