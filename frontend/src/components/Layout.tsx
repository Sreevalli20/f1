import { useEffect, useMemo, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import {
  CloudSun,
  Flag,
  FlaskConical,
  LayoutDashboard,
  Menu,
  Radio,
  Search,
  Users,
  X,
  Factory,
} from 'lucide-react'
import { useApi } from '../lib/api'
import { useSeason } from '../context/SeasonContext'
import { cx } from '../lib/utils'
import type { DriverListResponse, RaceListResponse } from '../types/api'

const NAV = [
  { to: '/', label: 'Season Overview', icon: LayoutDashboard, end: true },
  { to: '/races', label: 'Race Explorer', icon: Flag },
  { to: '/drivers', label: 'Driver Intelligence', icon: Users },
  { to: '/teams', label: 'Team Performance', icon: Factory },
  { to: '/strategy', label: 'Strategy Lab', icon: FlaskConical },
  { to: '/live', label: 'Live Race Centre', icon: Radio },
  { to: '/weather', label: 'Weather Intelligence', icon: CloudSun },
]

function Logo() {
  return (
    <Link to="/" className="flex items-center gap-3 px-2">
      <div className="relative flex h-11 w-11 items-center justify-center rounded-xl border border-pit-accent/60 bg-gradient-to-br from-pit-accent to-red-900 shadow-glow">
        <Flag className="h-5 w-5 text-white" />
        <span className="absolute -right-1 -top-1 h-2.5 w-2.5 rounded-full bg-white" />
      </div>
      <div>
        <div className="font-display text-xl font-bold leading-none tracking-[0.16em] text-white">F1 PIT WALL</div>
        <div className="mt-1 text-[10px] font-semibold uppercase tracking-[0.34em] text-pit-muted">Race Intelligence</div>
      </div>
    </Link>
  )
}

function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  return (
    <>
      <div className={cx('fixed inset-0 z-30 bg-black/60 backdrop-blur-sm transition lg:hidden', open ? 'opacity-100' : 'pointer-events-none opacity-0')} onClick={onClose} />
      <aside className={cx('fixed inset-y-0 left-0 z-40 flex w-[280px] flex-col border-r border-pit-border bg-[#0b101a]/95 px-4 py-6 backdrop-blur transition-transform duration-300 lg:translate-x-0', open ? 'translate-x-0' : '-translate-x-full')}>
        <div className="mb-8 flex items-center justify-between">
          <Logo />
          <button className="rounded-lg p-2 text-pit-muted hover:bg-white/5 hover:text-white lg:hidden" onClick={onClose} aria-label="Close menu">
            <X className="h-5 w-5" />
          </button>
        </div>
        <nav className="flex-1 space-y-1.5">
          {NAV.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              onClick={onClose}
              className={({ isActive }) => cx('relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold text-pit-muted transition hover:bg-white/5 hover:text-white', isActive && 'nav-active')}
            >
              <Icon className="h-4.5 w-4.5" />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="mt-6 rounded-2xl border border-pit-border bg-pit-card p-4">
          <div className="text-[10px] font-bold uppercase tracking-[0.24em] text-pit-muted">Data Source</div>
          <div className="mt-2 text-sm font-semibold text-white">OpenF1 · 2025</div>
          <div className="mt-1 text-xs leading-relaxed text-pit-muted">Verified historical records. No simulated telemetry.</div>
        </div>
      </aside>
    </>
  )
}

function GlobalSearch() {
  const [query, setQuery] = useState('')
  const [debounced, setDebounced] = useState('')
  const [open, setOpen] = useState(false)
  const navigate = useNavigate()
  const { year } = useSeason()

  useEffect(() => {
    const timer = window.setTimeout(() => setDebounced(query.trim()), 220)
    return () => window.clearTimeout(timer)
  }, [query])

  const enabled = debounced.length >= 2
  const drivers = useApi<DriverListResponse>(enabled ? `/api/drivers?year=${year}&q=${encodeURIComponent(debounced)}` : null, [debounced, year])
  const races = useApi<RaceListResponse>(enabled ? `/api/races?year=${year}&q=${encodeURIComponent(debounced)}` : null, [debounced, year])

  const results = useMemo(() => ({
    drivers: (drivers.data?.drivers ?? []).slice(0, 5),
    races: (races.data?.races ?? []).slice(0, 5),
  }), [drivers.data, races.data])

  const chooseDriver = (driverNumber: number) => {
    setOpen(false)
    setQuery('')
    navigate(`/drivers/${driverNumber}`)
  }
  const chooseRace = (sessionKey: number) => {
    setOpen(false)
    setQuery('')
    navigate(`/races/${sessionKey}`)
  }

  return (
    <div className="relative w-full max-w-xl">
      <div className="flex items-center gap-2 rounded-xl border border-pit-border bg-pit-surface px-3 py-2 transition focus-within:border-pit-accent/70 focus-within:ring-2 focus-within:ring-pit-accent/20">
        <Search className="h-4 w-4 shrink-0 text-pit-muted" />
        <input
          value={query}
          onChange={(event) => {
            setQuery(event.target.value)
            setOpen(true)
          }}
          onFocus={() => setOpen(true)}
          placeholder="Search drivers, teams, circuits…"
          className="w-full bg-transparent text-sm text-white outline-none placeholder:text-pit-muted"
        />
        {query && <button onClick={() => { setQuery(''); setDebounced('') }} className="text-pit-muted hover:text-white"><X className="h-4 w-4" /></button>}
      </div>
      {open && enabled && (
        <div className="absolute left-0 right-0 top-12 z-50 overflow-hidden rounded-2xl border border-pit-border bg-[#0d1420] shadow-card">
          <div className="max-h-[420px] overflow-auto p-2">
            {results.drivers.length > 0 && (
              <div className="mb-2">
                <div className="px-3 py-2 text-[10px] font-bold uppercase tracking-[0.24em] text-pit-muted">Drivers</div>
                {results.drivers.map((driver) => (
                  <button key={`d-${driver.driver_number}-${driver.full_name}`} onClick={() => chooseDriver(driver.driver_number)} className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-left hover:bg-white/5">
                    <span className="text-sm font-semibold text-white">{driver.full_name}</span>
                    <span className="text-xs text-pit-muted">#{driver.driver_number} · {driver.team_name}</span>
                  </button>
                ))}
              </div>
            )}
            {results.races.length > 0 && (
              <div>
                <div className="px-3 py-2 text-[10px] font-bold uppercase tracking-[0.24em] text-pit-muted">Races</div>
                {results.races.map((race) => (
                  <button key={`r-${race.session_key}`} onClick={() => chooseRace(race.session_key)} className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-left hover:bg-white/5">
                    <span className="text-sm font-semibold text-white">{race.meeting_name}</span>
                    <span className="text-xs text-pit-muted">{race.race_date} · {race.circuit}</span>
                  </button>
                ))}
              </div>
            )}
            {!results.drivers.length && !results.races.length && !drivers.loading && !races.loading && (
              <div className="px-4 py-6 text-sm text-pit-muted">No matching drivers or races.</div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function Topbar({ onMenu }: { onMenu: () => void }) {
  const { year, setYear, years } = useSeason()
  const location = useLocation()
  const current = NAV.find((item) => item.to === '/' ? location.pathname === '/' : location.pathname.startsWith(item.to))

  return (
    <header className="sticky top-0 z-20 border-b border-pit-border bg-[#080B12]/80 backdrop-blur-xl">
      <div className="flex items-center gap-3 px-4 py-3 lg:px-8">
        <button className="rounded-lg border border-pit-border bg-pit-surface p-2 text-pit-muted hover:text-white lg:hidden" onClick={onMenu} aria-label="Open menu">
          <Menu className="h-5 w-5" />
        </button>
        <div className="hidden min-w-[190px] md:block">
          <div className="text-[10px] font-bold uppercase tracking-[0.26em] text-pit-muted">Current Module</div>
          <div className="font-display text-lg font-bold text-white">{current?.label ?? 'F1 Pit Wall'}</div>
        </div>
        <GlobalSearch />
        <div className="ml-auto flex items-center gap-2">
          <label className="hidden text-[10px] font-bold uppercase tracking-[0.2em] text-pit-muted sm:block">Season</label>
          <select value={year} onChange={(event) => setYear(Number(event.target.value))} className="rounded-lg border border-pit-border bg-pit-surface px-3 py-2 text-sm font-semibold text-white outline-none focus:border-pit-accent/70">
            {years.map((item) => <option key={item} value={item}>{item}</option>)}
          </select>
          <span className="hidden items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1.5 text-xs font-semibold text-emerald-200 xl:flex">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" /> DB LIVE
          </span>
        </div>
      </div>
    </header>
  )
}

export default function Layout() {
  const [open, setOpen] = useState(false)
  const location = useLocation()

  useEffect(() => setOpen(false), [location.pathname])

  return (
    <div className="min-h-screen bg-pit-bg">
      <Sidebar open={open} onClose={() => setOpen(false)} />
      <div className="lg:pl-[280px]">
        <Topbar onMenu={() => setOpen(true)} />
        <main className="mx-auto max-w-[1600px] px-4 py-6 lg:px-8 lg:py-8">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname}
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.22, ease: 'easeOut' }}
            >
              <Outlet />
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  )
}
