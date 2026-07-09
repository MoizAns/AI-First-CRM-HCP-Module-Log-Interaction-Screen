import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import Dashboard from './pages/Dashboard.jsx'
import HCPDirectory from './pages/HCPDirectory.jsx'
import LogInteraction from './pages/LogInteraction.jsx'
import InteractionHistory from './pages/InteractionHistory.jsx'

export default function App() {
  return (
    <div className="app-shell">
      <Navbar />
      <main className="app-main">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/hcp-directory" element={<HCPDirectory />} />
          <Route path="/log-interaction" element={<LogInteraction />} />
          <Route path="/history" element={<InteractionHistory />} />
        </Routes>
      </main>
    </div>
  )
}
