export type ApiRow = Record<string, any>

export interface HealthResponse {
  status: string
  database: string
  database_path: string
  available_years: number[]
  table_counts: Record<string, number>
  live_telemetry: boolean
  timestamp: string
}

export interface SeasonOverview {
  year: number
  kpis: Record<string, number | string | null>
  bounds: ApiRow
  session_types: ApiRow[]
  calendar: ApiRow[]
  race_winners: ApiRow[]
  team_summary: ApiRow[]
}

export interface RaceListResponse {
  year: number
  races: ApiRow[]
}

export interface DriverListResponse {
  year: number
  drivers: ApiRow[]
}

export interface DriverDetailResponse {
  year: number
  driver: ApiRow
  profile: ApiRow | null
  results: ApiRow[]
  team_transitions: ApiRow[]
  points_by_race: ApiRow[]
}

export interface TeamResponse {
  year: number
  teams: ApiRow[]
  pit_rankings: ApiRow[]
  roster: ApiRow[]
  selected_teams?: ApiRow[]
  selected_roster?: ApiRow[]
  selected_pit_rankings?: ApiRow[]
}

export interface StrategyOverviewResponse {
  year: number
  strategy_distribution: ApiRow[]
  performance_by_strategy: ApiRow[]
  strategy_per_driver: ApiRow[]
  tyre_compound_usage: ApiRow[]
  winning_start_tyres: ApiRow[]
  longest_stints: ApiRow[]
  fastest_pit_stops: ApiRow[]
  team_pit_rankings: ApiRow[]
  race_strategy?: ApiRow[]
  race_strategy_detail?: ApiRow[]
}

export interface StrategyLeaderboardsResponse {
  year: number
  fastest_pit_stops: ApiRow[]
  longest_stints: ApiRow[]
  team_pit_rankings: ApiRow[]
  winning_start_tyres: ApiRow[]
  tyre_compound_usage: ApiRow[]
}

export interface WeatherOverviewResponse {
  year: number
  summary_by_race: ApiRow[]
  coverage: ApiRow[]
  rainy_vs_dry: ApiRow[]
  temperature_bands: ApiRow[]
  pit_correlation: ApiRow[]
  samples?: ApiRow[]
}

export interface LiveStatusResponse {
  live_available: boolean
  authorization: string
  message: string
  sessions: ApiRow[]
  latest_race: ApiRow | null
  latest_classification: ApiRow[]
  checked_at: string
}
