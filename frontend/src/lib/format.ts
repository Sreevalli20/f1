export function fmtInt(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—'
  const n = Number(value)
  return Number.isFinite(n) ? n.toLocaleString() : '—'
}

export function fmtFloat(value: unknown, digits = 2): string {
  if (value === null || value === undefined || value === '') return '—'
  const n = Number(value)
  return Number.isFinite(n) ? n.toFixed(digits) : '—'
}

export function fmtGap(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—'
  const n = Number(value)
  if (!Number.isFinite(n)) return '—'
  if (n >= 10000) return '+LAP'
  const mins = Math.floor(n / 60)
  const secs = n - mins * 60
  return mins ? `${mins}:${secs.toFixed(3).padStart(6, '0')}` : secs.toFixed(3)
}

export function fmtPosition(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—'
  const n = Number(value)
  return Number.isFinite(n) ? `P${Math.trunc(n)}` : '—'
}

export function statusLabel(row: ApiRowLike): string {
  if (row.dns) return 'DNS'
  if (row.dsq) return 'DSQ'
  if (row.dnf) return 'DNF'
  return 'FIN'
}

type ApiRowLike = Record<string, any>

export const TYRE_COLOURS: Record<string, string> = {
  SOFT: '#E10600',
  MEDIUM: '#F5C400',
  HARD: '#E8E8E8',
  INTERMEDIATE: '#00A651',
  WET: '#0B5FFF',
}

export function tyreColour(compound: unknown): string {
  if (!compound) return '#5A6A80'
  return TYRE_COLOURS[String(compound).toUpperCase()] ?? '#5A6A80'
}

export function teamColour(colour: unknown): string {
  if (!colour) return '#9AA7B8'
  const hex = String(colour).trim().replace(/^#/, '')
  return /^[0-9a-fA-F]{6}$/.test(hex) ? `#${hex}` : '#9AA7B8'
}

export function strategyColour(strategy: unknown): string {
  const map: Record<string, string> = {
    ZERO_STOP: '#5A6A80',
    ONE_STOP: '#00A651',
    TWO_STOP: '#F5C400',
    THREE_STOP: '#E10600',
    FOUR_PLUS_STOP: '#B14AED',
    UNKNOWN: '#283244',
  }
  return map[String(strategy)] ?? '#9CA3AF'
}

export function fmtDate(value: unknown): string {
  if (!value) return '—'
  return String(value).slice(0, 10)
}
