import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Landing from './pages/Landing'
import Playground from './pages/Playground'
import Dashboard from './pages/Dashboard'
import Incidents from './pages/Incidents'
import Analysis from './pages/Analysis'
import Training from './pages/Training'
import Documentation from './pages/Documentation'

function App() {
  return (
    <Routes>
      {/* Public pages without sidebar */}
      <Route path="/" element={<Landing />} />
      <Route path="/playground" element={<Playground />} />

      {/* App pages with sidebar */}
      <Route
        path="/dashboard"
        element={
          <Layout>
            <Dashboard />
          </Layout>
        }
      />
      <Route
        path="/incidents"
        element={
          <Layout>
            <Incidents />
          </Layout>
        }
      />
      <Route
        path="/analysis"
        element={
          <Layout>
            <Analysis />
          </Layout>
        }
      />
      <Route
        path="/training"
        element={
          <Layout>
            <Training />
          </Layout>
        }
      />
      <Route
        path="/docs"
        element={
          <Layout>
            <Documentation />
          </Layout>
        }
      />
    </Routes>
  )
}

export default App
