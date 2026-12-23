import { useMemo, useState } from 'react'
import { AlertTriangle, Radio, ShieldAlert, Timer } from 'lucide-react'
import { useApi } from '../lib/api'
import Chart from '../components/Chart'
import DataTable from '../components/DataTable'
import { Badge, Card, EmptyState, ErrorState, Input, KpiCard, LoadingState, PageHeader } from '../components/ui'
import { fmtInt, fmtPosition, statusLabel, teamColour } from '../lib/format'
import type { ApiRow, LiveStatusResponse } from '../types/api'

function statusTone(status: string) {
  if (status === 'COMPLETED') return 'green'
  if (status === 'CANCELLED') return 'red'
  if (status.includes('SCHEDULED')) return 'yellow'
  return 'blue'
}

export default function LiveRaceCentre() {
  const live = useApi<LiveStatusResponse>('/api/live/status')
  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState('ALL')

  const sessions = useMemo(() => {
    return (live.data?.sessions ?? []).filter((row: ApiRow) => {
      const matchesType = typeFilter === 'ALL' || row.session_type === typeFilter
      const needle = search.toLowerCase()
      const matchesSearch = !needle || [row.meeting_name, row.circuit, row.location, row.session_name].some((value) => String(value ?? '').toLowerCase().includes(needle))
      return matchesType && matchesSearch
    })
  }, [live.data, search, typeFilter])

  const typeCounts = useMemo(() => {
    const counts = new Map<string, number>()
    ;(live.data?.sessions ?? []).forEach((row: ApiRow) => counts.set(row.session_type, (counts.get(row.session_type) ?? 0) + 1))
    return [...counts.entries()].sort((a, b) => b[1] - a[1])
  }, [live.data])

  const sessionTypeTrace = useMemo(() => [{
    type: 'bar',
    x: typeCounts.map(([type]) => type),
    y: typeCounts.map(([, count]) => count),
    marker: { color: '#E10600' },
  }], [typeCounts])

  if (live.loading) return <LoadingState label="Checking live data authorization" />
  if (live.error) return <ErrorState message={live.error.message} onRetry={() => window.location.reload()} />
  if (!live.data) return <EmptyState title="Live status unavailable" />

  return (
    <div>
      <PageHeader
        eyebrow="Live Race Centre"
        title="Race Control"
        subtitle="Session status from verified records, with live telemetry explicitly gated by OpenF1 authorization."
        actions={<Badge tone="red"><Radio className="mr-1 h-3.5 w-3.5" /> Live telemetry unavailable</Badge>}
      />

      <div className="mb-6 rounded-2xl border border-pit-accent/50 bg-gradient-to-r from-pit-accent/10 via-pit-card to-pit-card p-5">
        <div className="flex flex-col gap-4 md:flex-row md:items-center">
          <div className="rounded-2xl bg-pit-accent/20 p-4 text-pit-accent"><AlertTriangle className="h-7 w-7" /></div>
          <div className="flex-1">
            <div className="font-display text-2xl font-bold tracking-wide text-pit-accent">LIVE TELEMETRY UNAVAILABLE</div>
            <p className="mt-1 max-w-4xl text-sm leading-relaxed text-pit-muted">{live.data.message}</p>
          </div>
          <Badge tone={live.data.authorization === 'present' ? 'yellow' : 'muted'}><ShieldAlert className="mr-1 h-3.5 w-3.5" /> Auth: {live.data.authorization}</Badge>
        </div>
      </div>

      <div className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard label="Sessions" value={fmtInt(live.data.sessions.length)} hint="all 2025 session types" />
        <KpiCard label="Completed" value={fmtInt(live.data.sessions.filter((row) => row.status === 'COMPLETED').length)} hint="historical" />
        <KpiCard label="Scheduled Windows" value={fmtInt(live.data.sessions.filter((row) => String(row.status).includes('SCHEDULED')).length)} hint="clock window only" />
        <KpiCard label="Latest Race" value={live.data.latest_race?.meeting_name ?? '—'} hint={live.data.latest_race?.race_date ?? ''} accent />
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <Card>
          <div className="mb-4 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-white">Session Calendar</h2>
              <p className="text-xs text-pit-muted">Status is derived from scheduled windows; it does not confirm live running status.</p>
            </div>
            <div className="flex flex-1 gap-2 lg:max-w-md">
              <Input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Filter sessions" />
              <select value={typeFilter} onChange={(event) => setTypeFilter(event.target.value)} className="rounded-lg border border-pit-border bg-pit-surface px-3 py-2 text-sm text-white">
                <option value="ALL">All types</option>
                {typeCounts.map(([type]) => <option key={type} value={type}>{type}</option>)}
              </select>
            </div>
          </div>
          <DataTable
            rows={sessions}
            maxHeight={560}
            columns={[
              { key: 'date', label: 'Date' },
              { key: 'start_utc', label: 'Start UTC' },
              { key: 'end_utc', label: 'End UTC' },
              { key: 'session_type', label: 'Type' },
              { key: 'meeting_name', label: 'Event' },
              { key: 'circuit', label: 'Circuit' },
              { key: 'status', label: 'Status', render: (row) => <Badge tone={statusTone(row.status)}>{row.status}</Badge> },
            ]}
          />
        </Card>

        <div className="space-y-6">
          <Card>
            <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Session Mix</h2><p className="text-xs text-pit-muted">By session type</p></div><Timer className="h-5 w-5 text-pit-accent" /></div>
            {typeCounts.length ? <Chart data={sessionTypeTrace} height={240} layout={{ title: { text: ' ', font: { color: '#F9FAFB' } }, yaxis: { title: 'Sessions', gridcolor: '#263244' }, xaxis: { gridcolor: '#263244' } }} /> : <EmptyState />}
          </Card>
          <Card>
            <div className="mb-4 flex items-center justify-between"><div><h2 className="font-display text-xl font-bold text-white">Latest Verified Classification</h2><p className="text-xs text-pit-muted">Most recent completed race in dataset</p></div><Radio className="h-5 w-5 text-pit-accent" /></div>
            <DataTable
              rows={live.data.latest_classification.slice(0, 12)}
              maxHeight={420}
              columns={[
                { key: 'pos', label: 'Pos', render: (row) => fmtPosition(row.position) },
                { key: 'driver', label: 'Driver' },
                { key: 'team_name', label: 'Team', render: (row) => <span className="inline-flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-sm" style={{ background: teamColour(row.team_colour) }} />{row.team_name}</span> },
                { key: 'number_of_laps', label: 'Laps', align: 'right' },
                { key: 'status', label: 'Status', render: (row) => <Badge tone={statusLabel(row) === 'FIN' ? 'green' : 'red'}>{statusLabel(row)}</Badge> },
                { key: 'points', label: 'Pts', align: 'right' },
              ]}
            />
          </Card>
        </div>
      </div>
    </div>
  )
}
