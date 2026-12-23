import { useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import { BarChart3, Factory, Gauge, Trophy, Users } from 'lucide-react'
import { useApi } from '../lib/api'
import { useSeason } from '../context/SeasonContext'
import Chart from '../components/Chart'
import DataTable from '../components/DataTable'
import { Badge, Card, EmptyState, ErrorState, KpiCard, LoadingState, PageHeader, Select } from '../components/ui'
import { fmtFloat, fmtInt, teamColour } from '../lib/format'
import type { TeamResponse } from '../types/api'

const METRICS = [
  { key: 'points', label: 'Points' },
  { key: 'wins', label: 'Wins' },
  { key: 'podiums', label: 'Podiums' },
  { key: 'dnfs', label: 'DNFs' },
  { key: 'drivers', label: 'Drivers' },
]

export default function TeamPerformance() {
  const { year } = useSeason()
  const [selectedTeam, setSelectedTeam] = useState('')
  const [compareTeam, setCompareTeam] = useState('')
  const [metric, setMetric] = useState('points')

  const params = new URLSearchParams({ year: String(year) })
  if (selectedTeam) params.set('team_a', selectedTeam)
  if (compareTeam) params.set('team_b', compareTeam)
  const teamsApi = useApi<TeamResponse>(`/api/teams/comparison?${params.toString()}`, [year, selectedTeam, compareTeam])

  const teams = teamsApi.data?.teams ?? []
  const pitRankings = teamsApi.data?.pit_rankings ?? []
  const roster = teamsApi.data?.roster ?? []
  const activeTeam = selectedTeam || teams[0]?.team_name || ''
  const teamRow = teams.find((row) => row.team_name === activeTeam)
  const activeRoster = roster.filter((row) => row.team_name === activeTeam)
  const compareRow = compareTeam ? teams.find((row) => row.team_name === compareTeam) : null

  const comparisonTrace = useMemo(() => {
    const sorted = [...teams].sort((a, b) => Number(a[metric] ?? 0) - Number(b[metric] ?? 0))
    return [{
      type: 'bar',
      orientation: 'h',
      y: sorted.map((row) => row.team_name),
      x: sorted.map((row) => row[metric] ?? 0),
      marker: { color: sorted.map((row) => teamColour(row.team_colour)) },
      hovertemplate: '%{y}: %{x}<extra></extra>',
    }]
  }, [teams, metric])

  const pitTrace = useMemo(() => {
    const sorted = [...pitRankings].sort((a, b) => Number(a.avg_pit_duration ?? 999) - Number(b.avg_pit_duration ?? 999))
    return [{
      type: 'bar',
      orientation: 'h',
      y: sorted.map((row) => row.team_name),
      x: sorted.map((row) => row.avg_pit_duration),
      marker: { color: sorted.map((row) => teamColour(row.team_colour)) },
      hovertemplate: '%{y}: %{x}s<extra></extra>',
    }]
  }, [pitRankings])

  if (teamsApi.loading) return <LoadingState label="Loading constructor intelligence" />
  if (teamsApi.error) return <ErrorState message={teamsApi.error.message} onRetry={() => window.location.reload()} />
  if (!teams.length) return <EmptyState title="No team data" message="Constructor analytics are unavailable for this season." />

  return (
    <div>
      <PageHeader
        eyebrow="Team Performance"
        title="Constructor Intelligence"
        subtitle="Points, wins, pit performance, reliability and driver rosters across the paddock."
        actions={<Badge tone="yellow"><Factory className="mr-1 h-3.5 w-3.5" /> {teams.length} constructors</Badge>}
      />

      <Card className="mb-6">
        <div className="grid gap-4 lg:grid-cols-[1fr_1fr_220px]">
          <div>
            <label className="mb-1 block text-[10px] font-bold uppercase tracking-[0.2em] text-pit-muted">Primary Constructor</label>
            <Select value={activeTeam} onChange={(event) => setSelectedTeam(event.target.value)}>
              {teams.map((team) => <option key={team.team_name} value={team.team_name}>{team.team_name}</option>)}
            </Select>
          </div>
          <div>
            <label className="mb-1 block text-[10px] font-bold uppercase tracking-[0.2em] text-pit-muted">Compare With</label>
            <Select value={compareTeam} onChange={(event) => setCompareTeam(event.target.value)}>
              <option value="">None</option>
              {teams.filter((team) => team.team_name !== activeTeam).map((team) => <option key={team.team_name} value={team.team_name}>{team.team_name}</option>)}
            </Select>
          </div>
          <div>
            <label className="mb-1 block text-[10px] font-bold uppercase tracking-[0.2em] text-pit-muted">Chart Metric</label>
            <Select value={metric} onChange={(event) => setMetric(event.target.value)}>
              {METRICS.map((item) => <option key={item.key} value={item.key}>{item.label}</option>)}
            </Select>
          </div>
        </div>
      </Card>

      {teamRow && (
        <div className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-6">
          <KpiCard label="Constructor" value={teamRow.team_name} hint="selected team" accent />
          <KpiCard label="Wins" value={fmtInt(teamRow.wins)} />
          <KpiCard label="Podiums" value={fmtInt(teamRow.podiums)} />
          <KpiCard label="Points" value={fmtFloat(teamRow.points, 1)} />
          <KpiCard label="DNFs" value={fmtInt(teamRow.dnfs)} />
          <KpiCard label="Drivers" value={fmtInt(teamRow.drivers)} />
        </div>
      )}

      {compareRow && teamRow && (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mb-6">
          <Card>
            <h3 className="mb-4 font-display text-xl font-bold text-white">Head-to-Head</h3>
            <div className="grid gap-3 md:grid-cols-2">
              {[teamRow, compareRow].map((team) => (
                <div key={team.team_name} className="rounded-xl border border-pit-border bg-white/[0.03] p-4">
                  <div className="mb-3 flex items-center gap-2">
                    <span className="h-3 w-3 rounded-sm" style={{ background: teamColour(team.team_colour) }} />
                    <span className="font-display text-lg font-bold text-white">{team.team_name}</span>
                  </div>
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div><div className="font-display text-xl font-bold text-white">{fmtFloat(team.points, 1)}</div><div className="text-[10px] uppercase text-pit-muted">Pts</div></div>
                    <div><div className="font-display text-xl font-bold text-white">{fmtInt(team.wins)}</div><div className="text-[10px] uppercase text-pit-muted">Wins</div></div>
                    <div><div className="font-display text-xl font-bold text-white">{fmtInt(team.podiums)}</div><div className="text-[10px] uppercase text-pit-muted">Podiums</div></div>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </motion.div>
      )}

      <div className="grid gap-6 xl:grid-cols-2">
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Constructor Comparison</h2>
              <p className="text-xs text-pit-muted">By {metric}</p>
            </div>
            <BarChart3 className="h-5 w-5 text-pit-accent" />
          </div>
          <Chart data={comparisonTrace} height={Math.max(420, teams.length * 44)} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: metric, gridcolor: '#263244' }, yaxis: { gridcolor: '#263244' }, showlegend: false }} />
        </Card>
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Pit Performance</h2>
              <p className="text-xs text-pit-muted">Average pit duration by constructor</p>
            </div>
            <Gauge className="h-5 w-5 text-pit-accent" />
          </div>
          {pitRankings.length ? <Chart data={pitTrace} height={Math.max(420, pitRankings.length * 44)} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, xaxis: { title: 'Seconds', gridcolor: '#263244' }, yaxis: { gridcolor: '#263244' }, showlegend: false }} /> : <EmptyState title="No pit data" />}
        </Card>
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1fr_0.9fr]">
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Season Summary</h2>
              <p className="text-xs text-pit-muted">Constructor totals</p>
            </div>
            <Trophy className="h-5 w-5 text-pit-accent" />
          </div>
          <DataTable
            rows={teams}
            maxHeight={460}
            columns={[
              { key: 'team_name', label: 'Constructor', render: (row) => <span className="inline-flex items-center gap-2 font-semibold"><span className="h-2.5 w-2.5 rounded-sm" style={{ background: teamColour(row.team_colour) }} />{row.team_name}</span> },
              { key: 'drivers', label: 'Drivers', align: 'right', render: (row) => fmtInt(row.drivers) },
              { key: 'wins', label: 'Wins', align: 'right', render: (row) => fmtInt(row.wins) },
              { key: 'podiums', label: 'Podiums', align: 'right', render: (row) => fmtInt(row.podiums) },
              { key: 'points', label: 'Points', align: 'right', render: (row) => fmtFloat(row.points, 1) },
              { key: 'points_finishes', label: 'Pts Finishes', align: 'right', render: (row) => fmtInt(row.points_finishes) },
              { key: 'dnfs', label: 'DNFs', align: 'right', render: (row) => fmtInt(row.dnfs) },
            ]}
          />
        </Card>
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Driver Roster</h2>
              <p className="text-xs text-pit-muted">{activeTeam}</p>
            </div>
            <Users className="h-5 w-5 text-pit-accent" />
          </div>
          <DataTable
            rows={activeRoster}
            maxHeight={460}
            columns={[
              { key: 'driver', label: 'Driver' },
              { key: 'races', label: 'Races', align: 'right', render: (row) => fmtInt(row.races) },
              { key: 'points', label: 'Points', align: 'right', render: (row) => fmtFloat(row.points, 1) },
            ]}
          />
        </Card>
      </div>
    </div>
  )
}
