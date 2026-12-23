import { useMemo, useState } from 'react'
import { ArrowDown, ArrowUp, ArrowUpDown } from 'lucide-react'
import { cx } from '../lib/utils'
import { EmptyState } from './ui'
import type { ApiRow } from '../types/api'

export interface Column {
  key: string
  label: string
  render?: (row: ApiRow) => React.ReactNode
  align?: 'left' | 'right'
}

function sortValue(value: unknown): number | string {
  if (value === null || value === undefined || value === '') return Number.POSITIVE_INFINITY
  const n = Number(value)
  if (Number.isFinite(n) && String(value).trim() !== '') return n
  return String(value).toLowerCase()
}

export default function DataTable({
  rows,
  columns,
  emptyTitle,
  emptyMessage,
  maxHeight = 520,
}: {
  rows: ApiRow[]
  columns: Column[]
  emptyTitle?: string
  emptyMessage?: string
  maxHeight?: number
}) {
  const [sortKey, setSortKey] = useState<string | null>(null)
  const [direction, setDirection] = useState<'asc' | 'desc'>('asc')

  const sorted = useMemo(() => {
    if (!sortKey) return rows
    return [...rows].sort((a, b) => {
      const av = sortValue(a[sortKey])
      const bv = sortValue(b[sortKey])
      const cmp = typeof av === 'number' && typeof bv === 'number'
        ? av - bv
        : String(av).localeCompare(String(bv))
      return direction === 'asc' ? cmp : -cmp
    })
  }, [rows, sortKey, direction])

  if (!rows.length) return <EmptyState title={emptyTitle} message={emptyMessage} />

  const toggleSort = (key: string) => {
    if (sortKey === key) {
      setDirection((current) => (current === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortKey(key)
      setDirection('asc')
    }
  }

  return (
    <div className="glass-card overflow-hidden">
      <div className="overflow-auto" style={{ maxHeight }}>
        <table className="w-full min-w-[820px] border-collapse text-sm">
          <thead className="sticky top-0 z-10 bg-[#0d1420] text-left text-[11px] uppercase tracking-[0.16em] text-pit-muted">
            <tr>
              {columns.map((column) => (
                <th key={column.key} className={cx('border-b border-pit-border px-4 py-3 font-semibold', column.align === 'right' && 'text-right')}>
                  <button
                    type="button"
                    onClick={() => toggleSort(column.key)}
                    className={cx('inline-flex items-center gap-1 uppercase tracking-[0.16em] hover:text-white', column.align === 'right' && 'flex-row-reverse')}
                  >
                    {column.label}
                    {sortKey === column.key ? (
                      direction === 'asc' ? <ArrowUp className="h-3.5 w-3.5 text-pit-accent" /> : <ArrowDown className="h-3.5 w-3.5 text-pit-accent" />
                    ) : (
                      <ArrowUpDown className="h-3.5 w-3.5 opacity-40" />
                    )}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {sorted.map((row, index) => (
              <tr key={index} className="border-b border-white/5 transition hover:bg-white/[0.035]">
                {columns.map((column) => (
                  <td key={column.key} className={cx('px-4 py-3 text-pit-text', column.align === 'right' && 'text-right')}>
                    {column.render ? column.render(row) : row[column.key] ?? '—'}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
