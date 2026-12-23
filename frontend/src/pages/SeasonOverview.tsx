import { useMemo } from 'react'
import { motion } from 'framer-motion'
import { CalendarDays, Flag, Timer, Trophy, Users, Warehouse, CircleDot } from 'lucide-react'
import { useApi } from '../lib/api'
import { useSeason } from '../context/SeasonContext'
import Chart from '../components/Chart'
import DataTable from '../components/DataTable'
import { Badge, Card, EmptyState, ErrorState, KpiCard, LoadingState, PageHeader } from '../components/ui'
import { fmtFloat, fmtInt, teamColour } from '../lib/format'
import type { ApiRow, SeasonOverview } from '../types/api'

interface StandingsResponse {
  driver_standings: ApiRow[]
  top_finishers: ApiRow[]
  drivers_by_team: ApiRow[]
  points_by_race: ApiRow[]
}

export default function SeasonOverview() {
  const { year } = useSeason()
  const overview = useApi<SeasonOverview>(`/api/season/overview?year=${year}`, [year])
  const standings = useApi<StandingsResponse>(`/api/season/standings?year=${year}`, [year])

  const data = overview.data
  const kpis = data?.kpis ?? {}
  const winners = data?.race_winners ?? []
  const teams = data?.team_summary ?? []
  const driverStandings = standings.data?.driver_standings ?? []

  const winnerTrace = useMemo(() => {
    const colourMap = Object.fromEntries(winners.map((row) => [row.winner, teamColour(row.team_colour)]))
    return [{
      type: 'bar',
      orientation: 'h',
      y: winners.map((row) => row.winner),
      x: winners.map((row) => row.race_date),
      marker: { color: winners.map((row) => colourMap[row.winner] ?? '#9CA3AF') },
      hovertemplate: '%{y}<br>%{x}<extra></extra>',
    }]
  }, [winners])

  const constructorTrace = useMemo(() => {
    const sorted = [...teams].sort((a, b) => Number(a.points ?? 0) - Number(b.points ?? 0))
    return [{
      type: 'bar',
      orientation: 'h',
      y: sorted.map((row) => row.team_name),
      x: sorted.map((row) => row.points),
      marker: { color: sorted.map((row) => teamColour(row.team_colour)) },
      hovertemplate: '%{y}: %{x} pts<extra></extra>',
    }]
  }, [teams])

  const driverTrace = useMemo(() => {
    const top = [...driverStandings].sort((a, b) => Number(b.points ?? 0) - Number(a.points ?? 0)).slice(0, 20).reverse()
    return [{
      type: 'bar',
      orientation: 'h',
      y: top.map((row) => row.driver),
      x: top.map((row) => row.points),
      marker: { color: '#E10600' },
      hovertemplate: '%{y}: %{x} pts<extra></extra>',
    }]
  }, [driverStandings])

  if (overview.loading || standings.loading) return <LoadingState label="Loading season intelligence" />
  if (overview.error) return <ErrorState message={overview.error.message} onRetry={() => window.location.reload()} />
  if (!data) return <EmptyState title="Season unavailable" message="No season overview could be loaded from the database." />

  return (
    <div>
      <PageHeader
        eyebrow={`Formula 1 · ${year} Season`}
        title="Season Overview"
        subtitle="Championship standings, race winners, constructor performance and the verified 2025 calendar."
        actions={<Badge tone="red"><Trophy className="mr-1 h-3.5 w-3.5" /> Verified OpenF1 Data</Badge>}
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="Race Sessions" value={fmtInt(kpis.race_sessions)} hint="completed races with results" accent />
        <KpiCard label="Race Winners" value={fmtInt(kpis.unique_winners)} hint="unique drivers" />
        <KpiCard label="Pit Stops" value={fmtInt(kpis.total_pit_stops)} hint="recorded across season" />
        <KpiCard label="Fastest Pit" value={kpis.fastest_pit ? `${fmtFloat(kpis.fastest_pit, 3)}s` : '—'} hint="stationary time" />
        <KpiCard label="Podiums" value={fmtInt(kpis.podiums)} hint="top-3 finishes" />
        <KpiCard label="Drivers" value={fmtInt(kpis.drivers)} hint="classified" />
        <KpiCard label="Constructors" value={fmtInt(kpis.constructors)} hint="teams" />
        <KpiCard label="Season Window" value={data.bounds?.first_race ? `${String(data.bounds.first_race).slice(5)} → ${String(data.bounds.last_race).slice(5)}` : '—'} hint={`${fmtInt(data.bounds?.race_count)} races`} />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-2">
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="font-display text-xl font-bold text-white">Race Winners</h2>
                <p className="text-xs text-pit-muted">Calendar order · team colours</p>
              </div>
              <Flag className="h-5 w-5 text-pit-accent" />
            </div>
            {winners.length ? <Chart data={winnerTrace} height={Math.max(430, winners.length * 34)} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Date', gridcolor: '#263244' }, yaxis: { gridcolor: '#263244', autorange: 'reversed' }, showlegend: false }} /> : <EmptyState />}
          </Card>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="font-display text-xl font-bold text-white">Constructor Performance</h2>
                <p className="text-xs text-pit-muted">Season points by team</p>
              </div>
              <Warehouse className="h-5 w-5 text-pit-accent" />
            </div>
            {teams.length ? <Chart data={constructorTrace} height={Math.max(360, teams.length * 42)} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Points', gridcolor: '#263244' }, yaxis: { gridcolor: '#263244' }, showlegend: false }} /> : <EmptyState />}
          </Card>
        </motion.div>
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Driver Championship</h2>
              <p className="text-xs text-pit-muted">Top 20 by season points</p>
            </div>
            <Users className="h-5 w-5 text-pit-accent" />
          </div>
          {driverStandings.length ? <Chart data={driverTrace} height={520} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Points', gridcolor: '#263244' }, yaxis: { gridcolor: '#263244', autorange: 'reversed' }, showlegend: false }} /> : <EmptyState />}
        </Card>

        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Session Types</h2>
              <p className="text-xs text-pit-muted">All ingested sessions</p>
            </div>
            <CircleDot className="h-5 w-5 text-pit-accent" />
          </div>
          <DataTable
            rows={data.session_types}
            maxHeight={240}
            columns={[
              { key: 'session_type', label: 'Session' },
              { key: 'session_count', label: 'Count', align: 'right', render: (row) => fmtInt(row.session_count) },
            ]}
          />
          <div className="mt-4 flex items-center gap-2 text-xs text-pit-muted"><CalendarDays className="h-4 w-4" /> Calendar includes {data.calendar.length} race sessions.</div>
        </Card>
      </div>

      <div className="mt-6">
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Race Calendar</h2>
              <p className="text-xs text-pit-muted">Grand Prix schedule and classified entries</p>
            </div>
            <Timer className="h-5 w-5 text-pit-accent" />
          </div>
          <DataTable
            rows={data.calendar}
            columns={[
              { key: 'race_date', label: 'Date' },
              { key: 'meeting_name', label: 'Grand Prix' },
              { key: 'location', label: 'Location' },
              { key: 'country_name', label: 'Country' },
              { key: 'circuit', label: 'Circuit' },
              { key: 'classified_entries', label: 'Classified', align: 'right', render: (row) => fmtInt(row.classified_entries) },
              { key: 'days_since_previous', label: 'Gap', align: 'right', render: (row) => row.days_since_previous == null ? '—' : `${fmtFloat(row.days_since_previous, 0)}d` },
            ]}
          />
        </Card>
      </div>
    </div>
  )
}
