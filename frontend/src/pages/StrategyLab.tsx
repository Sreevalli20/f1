import { useMemo, useState } from 'react'
import { FlaskConical, Gauge, Medal, Timer, Trophy } from 'lucide-react'
import { useApi } from '../lib/api'
import { useSeason } from '../context/SeasonContext'
import Chart from '../components/Chart'
import DataTable from '../components/DataTable'
import { Badge, Card, EmptyState, ErrorState, KpiCard, LoadingState, PageHeader, Select } from '../components/ui'
import { fmtDate, fmtFloat, fmtInt, strategyColour, teamColour, tyreColour } from '../lib/format'
import type { RaceListResponse, StrategyLeaderboardsResponse, StrategyOverviewResponse } from '../types/api'

const STRATEGY_ORDER = ['ZERO_STOP', 'ONE_STOP', 'TWO_STOP', 'THREE_STOP', 'FOUR_PLUS_STOP', 'UNKNOWN']

export default function StrategyLab() {
  const { year } = useSeason()
  const [sessionKey, setSessionKey] = useState('')
  const overview = useApi<StrategyOverviewResponse>(`/api/strategy/overview?year=${year}${sessionKey ? `&session_key=${sessionKey}` : ''}`, [year, sessionKey])
  const leaderboards = useApi<StrategyLeaderboardsResponse>(`/api/strategy/leaderboards?year=${year}`, [year])
  const races = useApi<RaceListResponse>(`/api/races?year=${year}`, [year])

  const data = overview.data
  const boards = leaderboards.data
  const raceRows = races.data?.races ?? []
  const selectedRace = raceRows.find((race) => String(race.session_key) === sessionKey) ?? raceRows[0]

  const distribution = useMemo(() => {
    const rows = data?.strategy_distribution ?? []
    return [...rows].sort((a, b) => STRATEGY_ORDER.indexOf(a.strategy) - STRATEGY_ORDER.indexOf(b.strategy))
  }, [data])

  const perf = data?.performance_by_strategy ?? []
  const compounds = data?.tyre_compound_usage ?? []
  const winners = data?.winning_start_tyres ?? []
  const raceDetail = data?.race_strategy_detail ?? []
  const raceMix = data?.race_strategy ?? []

  const pieTrace = useMemo(() => [{
    type: 'pie',
    hole: 0.48,
    labels: distribution.map((row) => row.strategy),
    values: distribution.map((row) => row.driver_races),
    marker: { colors: distribution.map((row) => strategyColour(row.strategy)) },
    textinfo: 'label+percent',
    textfont: { color: '#F9FAFB' },
    hovertemplate: '%{label}: %{value} driver-races<extra></extra>',
  }], [distribution])

  const avgPositionTrace = useMemo(() => [{
    type: 'bar',
    x: perf.map((row) => row.strategy),
    y: perf.map((row) => row.avg_position),
    marker: { color: perf.map((row) => strategyColour(row.strategy)) },
    hovertemplate: '%{x}: %{y}<extra></extra>',
  }], [perf])

  const winsTrace = useMemo(() => [{
    type: 'bar',
    x: perf.map((row) => row.strategy),
    y: perf.map((row) => row.wins),
    marker: { color: perf.map((row) => strategyColour(row.strategy)) },
    hovertemplate: '%{x}: %{y} wins<extra></extra>',
  }], [perf])

  const compoundTrace = useMemo(() => {
    const rows = [...compounds].sort((a, b) => Number(b.stints ?? 0) - Number(a.stints ?? 0))
    return [{
      type: 'bar',
      orientation: 'h',
      y: rows.map((row) => row.compound),
      x: rows.map((row) => row.stints),
      marker: { color: rows.map((row) => tyreColour(row.compound)) },
      hovertemplate: '%{y}: %{x} stints<extra></extra>',
    }]
  }, [compounds])

  const startTyreSummary = useMemo(() => {
    const counts = new Map<string, number>()
    winners.forEach((row) => counts.set(row.starting_compound, (counts.get(row.starting_compound) ?? 0) + 1))
    return [...counts.entries()].map(([compound, wins]) => ({ compound, wins }))
  }, [winners])

  const startTyreTrace = useMemo(() => [{
    type: 'pie',
    hole: 0.48,
    labels: startTyreSummary.map((row) => row.compound),
    values: startTyreSummary.map((row) => row.wins),
    marker: { colors: startTyreSummary.map((row) => tyreColour(row.compound)) },
    textinfo: 'label+value',
    textfont: { color: '#F9FAFB' },
  }], [startTyreSummary])

  const longestTrace = useMemo(() => {
    const rows = [...(boards?.longest_stints ?? data?.longest_stints ?? [])].slice(0, 15).reverse()
    return [{
      type: 'bar',
      orientation: 'h',
      y: rows.map((row) => row.driver),
      x: rows.map((row) => row.stint_laps),
      marker: { color: rows.map((row) => tyreColour(row.compound)) },
      hovertemplate: '%{y}: %{x} laps<extra></extra>',
    }]
  }, [boards, data])

  const fastestTrace = useMemo(() => {
    const rows = [...(boards?.fastest_pit_stops ?? data?.fastest_pit_stops ?? [])].slice(0, 20).reverse()
    return [{
      type: 'bar',
      orientation: 'h',
      y: rows.map((row) => row.driver),
      x: rows.map((row) => row.pit_duration),
      marker: { color: '#E10600' },
      hovertemplate: '%{y}: %{x}s<extra></extra>',
    }]
  }, [boards, data])

  const raceMixTrace = useMemo(() => [{
    type: 'bar',
    x: raceMix.map((row) => row.strategy),
    y: raceMix.map((row) => row.drivers),
    marker: { color: raceMix.map((row) => strategyColour(row.strategy)) },
    hovertemplate: '%{x}: %{y} drivers<extra></extra>',
  }], [raceMix])

  if (overview.loading || leaderboards.loading) return <LoadingState label="Loading strategy analytics" />
  if (overview.error) return <ErrorState message={overview.error.message} onRetry={() => window.location.reload()} />
  if (!data) return <EmptyState title="Strategy data unavailable" />

  return (
    <div>
      <PageHeader
        eyebrow="Strategy Lab"
        title="Pit Strategy Intelligence"
        subtitle="One-stop versus multi-stop performance, tyre compounds, stint lengths and pit-stop benchmarks."
        actions={<Badge tone="red"><FlaskConical className="mr-1 h-3.5 w-3.5" /> Verified methodology</Badge>}
      />

      <Card className="mb-6">
        <div className="rounded-xl border border-pit-border bg-white/[0.03] p-4 text-sm leading-relaxed text-pit-muted">
          <span className="font-semibold text-white">Methodology:</span> stop counts are derived per driver per race from tyre-stint records (<code>stint_count − 1</code>), falling back to pit-stop records when stint data is missing. Missing records are classified as <code>UNKNOWN</code>, never assumed zero-stop.
        </div>
      </Card>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="Driver-Races" value={fmtInt(distribution.reduce((sum, row) => sum + Number(row.driver_races ?? 0), 0))} hint="classified strategies" />
        <KpiCard label="One-Stop Share" value={`${fmtFloat((distribution.find((row) => row.strategy === 'ONE_STOP')?.driver_races ?? 0) / Math.max(1, distribution.reduce((sum, row) => sum + Number(row.driver_races ?? 0), 0)) * 100, 1)}%`} hint="of strategy runs" accent />
        <KpiCard label="Winning Start Tyres" value={fmtInt(startTyreSummary.reduce((sum, row) => sum + row.wins, 0))} hint="races with stint data" />
        <KpiCard label="Fastest Stop" value={boards?.fastest_pit_stops?.[0]?.pit_duration ? `${fmtFloat(boards.fastest_pit_stops[0].pit_duration, 3)}s` : '—'} hint="season benchmark" />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-2">
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Strategy Distribution</h2><p className="text-xs text-pit-muted">Driver-race stop strategies</p></div><FlaskConical className="h-5 w-5 text-pit-accent" /></div>
          {distribution.length ? <Chart data={pieTrace} height={360} /> : <EmptyState />}
        </Card>
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Performance by Strategy</h2><p className="text-xs text-pit-muted">Average finish and wins</p></div><Trophy className="h-5 w-5 text-pit-accent" /></div>
          <div className="grid gap-4 md:grid-cols-2">
            {perf.length ? <Chart data={avgPositionTrace} height={280} layout={{ title: { text: 'Avg position', font: { color: '#F9FAFB' } }, yaxis: { autorange: 'reversed', gridcolor: '#263244' } }} /> : <EmptyState />}
            {perf.length ? <Chart data={winsTrace} height={280} layout={{ title: { text: 'Wins', font: { color: '#F9FAFB' } } }} /> : <EmptyState />}
          </div>
        </Card>
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-2">
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Tyre Compound Usage</h2><p className="text-xs text-pit-muted">Season stint counts</p></div><Medal className="h-5 w-5 text-pit-accent" /></div>
          {compounds.length ? <Chart data={compoundTrace} height={Math.max(320, compounds.length * 48)} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Stints', gridcolor: '#263244' }, yaxis: { gridcolor: '#263244' }, showlegend: false }} /> : <EmptyState />}
        </Card>
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Winning Start Tyres</h2><p className="text-xs text-pit-muted">First stint compound for winners</p></div><Trophy className="h-5 w-5 text-pit-accent" /></div>
          {startTyreSummary.length ? <Chart data={startTyreTrace} height={340} /> : <EmptyState title="No winning stint data" />}
        </Card>
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-2">
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Longest Stints</h2><p className="text-xs text-pit-muted">Top 15 lap ranges</p></div><Timer className="h-5 w-5 text-pit-accent" /></div>
          {(boards?.longest_stints ?? data.longest_stints).length ? <Chart data={longestTrace} height={460} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Laps', gridcolor: '#263244' }, yaxis: { gridcolor: '#263244' }, showlegend: false }} /> : <EmptyState />}
        </Card>
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Fastest Pit Stops</h2><p className="text-xs text-pit-muted">Top 20 recorded stops</p></div><Gauge className="h-5 w-5 text-pit-accent" /></div>
          {(boards?.fastest_pit_stops ?? data.fastest_pit_stops).length ? <Chart data={fastestTrace} height={520} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Seconds', gridcolor: '#263244' }, yaxis: { gridcolor: '#263244' }, showlegend: false }} /> : <EmptyState />}
        </Card>
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-2">
        <Card>
          <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Team Pit Rankings</h2><p className="text-xs text-pit-muted">Average stationary time</p></div><Gauge className="h-5 w-5 text-pit-accent" /></div>
          <DataTable
            rows={boards?.team_pit_rankings ?? data.team_pit_rankings}
            maxHeight={380}
            columns={[
              { key: 'team_name', label: 'Constructor', render: (row) => <span className="inline-flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-sm" style={{ background: teamColour(row.team_colour) }} />{row.team_name}</span> },
              { key: 'total_stops', label: 'Stops', align: 'right', render: (row) => fmtInt(row.total_stops) },
              { key: 'avg_pit_duration', label: 'Avg Pit', align: 'right', render: (row) => `${fmtFloat(row.avg_pit_duration, 3)}s` },
              { key: 'fastest_stop', label: 'Fastest', align: 'right', render: (row) => row.fastest_stop == null ? '—' : `${fmtFloat(row.fastest_stop, 3)}s` },
              { key: 'driver_races', label: 'Car-Races', align: 'right', render: (row) => fmtInt(row.driver_races) },
            ]}
          />
        </Card>

        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Race-Specific Strategy</h2>
              <p className="text-xs text-pit-muted">Driver stop counts for a selected Grand Prix</p>
            </div>
            <Select value={sessionKey || String(selectedRace?.session_key ?? '')} onChange={(event) => setSessionKey(event.target.value)} className="max-w-[320px]">
              {raceRows.map((race) => <option key={race.session_key} value={race.session_key}>{race.race_date} — {race.meeting_name}</option>)}
            </Select>
          </div>
          {selectedRace && <div className="mb-4 text-sm text-pit-muted">{selectedRace.meeting_name} · {fmtDate(selectedRace.race_date)}</div>}
          {raceMix.length ? <Chart data={raceMixTrace} height={260} layout={{ title: { text: 'Strategy mix', font: { color: '#F9FAFB' } }, yaxis: { title: 'Drivers', gridcolor: '#263244' }, xaxis: { gridcolor: '#263244' } }} /> : <EmptyState title="No race strategy data" />}
          <div className="mt-4">
            <DataTable
              rows={raceDetail}
              maxHeight={280}
              columns={[
                { key: 'driver', label: 'Driver' },
                { key: 'team_name', label: 'Team' },
                { key: 'stops', label: 'Stops', align: 'right' },
                { key: 'strategy', label: 'Strategy', render: (row) => <Badge tone={row.strategy === 'ONE_STOP' ? 'green' : 'muted'}>{row.strategy}</Badge> },
                { key: 'position', label: 'Pos', align: 'right', render: (row) => row.position ?? '—' },
                { key: 'points', label: 'Pts', align: 'right', render: (row) => fmtFloat(row.points, 1) },
              ]}
            />
          </div>
        </Card>
      </div>
    </div>
  )
}
