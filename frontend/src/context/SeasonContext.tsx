import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { useApi } from '../lib/api'
import type { HealthResponse } from '../types/api'

interface SeasonContextValue {
  year: number
  setYear: (year: number) => void
  years: number[]
}

const SeasonContext = createContext<SeasonContextValue>({
  year: 2025,
  setYear: () => undefined,
  years: [2025],
})

export function SeasonProvider({ children }: { children: ReactNode }) {
  const [year, setYear] = useState(2025)
  const [years, setYears] = useState([2025])
  const health = useApi<HealthResponse>('/api/health')

  useEffect(() => {
    if (health.data?.available_years?.length) {
      setYears(health.data.available_years)
      if (!health.data.available_years.includes(year)) {
        setYear(health.data.available_years[health.data.available_years.length - 1])
      }
    }
  }, [health.data, year])

  const value = useMemo(() => ({ year, setYear, years }), [year, years])
  return <SeasonContext.Provider value={value}>{children}</SeasonContext.Provider>
}

export function useSeason() {
  return useContext(SeasonContext)
}
