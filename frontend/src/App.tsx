import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import SeasonOverview from './pages/SeasonOverview'
import RaceExplorer from './pages/RaceExplorer'
import DriverIntelligence from './pages/DriverIntelligence'
import TeamPerformance from './pages/TeamPerformance'
import StrategyLab from './pages/StrategyLab'
import LiveRaceCentre from './pages/LiveRaceCentre'
import WeatherIntelligence from './pages/WeatherIntelligence'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<SeasonOverview />} />
        <Route path="/races" element={<RaceExplorer />} />
        <Route path="/races/:sessionKey" element={<RaceExplorer />} />
        <Route path="/drivers" element={<DriverIntelligence />} />
        <Route path="/drivers/:driverNumber" element={<DriverIntelligence />} />
        <Route path="/teams" element={<TeamPerformance />} />
        <Route path="/strategy" element={<StrategyLab />} />
        <Route path="/live" element={<LiveRaceCentre />} />
        <Route path="/weather" element={<WeatherIntelligence />} />
        <Route path="*" element={<SeasonOverview />} />
      </Route>
    </Routes>
  )
}
