import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import {
  Activity,
  AlertCircle,
  ArrowLeft,
  Beaker,
  CheckCircle,
  Loader2,
  PlayCircle,
  Sparkles,
} from 'lucide-react'
import { api, IncidentData } from '@/lib/api'
import { getEventTypeName, getEventTypeColor, formatPercentage } from '@/lib/utils'
import ThemeToggle from '@/components/ThemeToggle'

const EVENT_TYPES = [
  { id: 0, name: 'Collision', color: 'bg-red-500' },
  { id: 1, name: 'Software Error', color: 'bg-yellow-500' },
  { id: 2, name: 'Hardware Failure', color: 'bg-orange-500' },
  { id: 3, name: 'Network Timeout', color: 'bg-blue-500' },
  { id: 4, name: 'Battery Critical', color: 'bg-purple-500' },
  { id: 5, name: 'Motor Overheating', color: 'bg-red-600' },
]

export default function Playground() {
  const [selectedEventType, setSelectedEventType] = useState(0)
  const [robotId, setRobotId] = useState('ROBOT-42')
  const [result, setResult] = useState<any>(null)

  const analyzeMutation = useMutation({
    mutationFn: api.analyzeIncident,
    onSuccess: (data: any) => {
      setResult(data)
    },
  })

  const generateAndAnalyze = () => {
    // Generate synthetic sensor data
    const sensorData = Array.from({ length: 200 }, () =>
      Array.from({ length: 64 }, () => Math.random() * 2 - 1)
    )

    const incidentData: IncidentData = {
      sensor_data: sensorData,
      event_type: selectedEventType,
      robot_id: robotId,
      timestamp: new Date().toISOString(),
      metadata: { source: 'playground' },
    }

    analyzeMutation.mutate(incidentData)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-950 via-dark-900 to-dark-950">
      {/* Navigation */}
      <nav className="sticky top-0 z-50 bg-dark-900/80 backdrop-blur-lg border-b border-dark-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-6">
              <Link to="/" className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
                  <Activity className="w-6 h-6 text-white" />
                </div>
                <span className="text-xl font-bold text-white">RoboForensics</span>
              </Link>
              <div className="flex items-center gap-2 px-3 py-1 bg-purple-500/10 border border-purple-500/20 rounded-full">
                <Beaker className="w-4 h-4 text-purple-400" />
                <span className="text-sm text-purple-400 font-medium">Playground</span>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <ThemeToggle />
              <Link
                to="/"
                className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
              >
                <ArrowLeft className="w-4 h-4" />
                Back to Home
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Header */}
        <div className="text-center space-y-4 mb-12">
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary-500/10 border border-primary-500/20 rounded-full text-primary-400 text-sm">
            <Sparkles className="w-4 h-4" />
            <span>Interactive Demo</span>
          </div>
          <h1 className="text-4xl md:text-5xl font-bold text-white">
            Try RoboForensics Live
          </h1>
          <p className="text-xl text-gray-400 max-w-3xl mx-auto">
            Generate synthetic incident data and see how our ML model analyzes it in real-time.
            No signup required.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Panel */}
          <div className="space-y-6">
            <div className="p-6 bg-dark-900 border border-dark-700 rounded-xl">
              <h2 className="text-2xl font-semibold text-white mb-6 flex items-center gap-2">
                <PlayCircle className="w-6 h-6 text-primary-400" />
                Configure Incident
              </h2>

              <div className="space-y-6">
                {/* Robot ID */}
                <div>
                  <label className="block text-sm font-medium text-gray-400 mb-2">
                    Robot ID
                  </label>
                  <input
                    type="text"
                    value={robotId}
                    onChange={(e) => setRobotId(e.target.value)}
                    placeholder="ROBOT-42"
                    className="w-full px-4 py-3 bg-dark-800 border border-dark-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-primary-500 transition-colors"
                  />
                </div>

                {/* Event Type */}
                <div>
                  <label className="block text-sm font-medium text-gray-400 mb-3">
                    Event Type
                  </label>
                  <div className="grid grid-cols-2 gap-3">
                    {EVENT_TYPES.map((type) => (
                      <button
                        key={type.id}
                        onClick={() => setSelectedEventType(type.id)}
                        className={`p-4 rounded-lg border transition-all ${
                          selectedEventType === type.id
                            ? 'bg-primary-500/20 border-primary-500 ring-2 ring-primary-500/50'
                            : 'bg-dark-800 border-dark-700 hover:border-dark-600'
                        }`}
                      >
                        <div className="flex items-center gap-3">
                          <div className={`w-3 h-3 rounded-full ${type.color}`}></div>
                          <span className="text-sm font-medium text-white">{type.name}</span>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Analyze Button */}
                <button
                  onClick={generateAndAnalyze}
                  disabled={analyzeMutation.isPending}
                  className="w-full px-6 py-4 bg-primary-600 hover:bg-primary-700 disabled:bg-dark-700 disabled:text-gray-500 text-white rounded-lg transition-colors flex items-center justify-center gap-2 text-lg font-medium"
                >
                  {analyzeMutation.isPending ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin" />
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <PlayCircle className="w-5 h-5" />
                      Run Analysis
                    </>
                  )}
                </button>

                {/* Info */}
                <div className="p-4 bg-blue-500/10 border border-blue-500/20 rounded-lg">
                  <div className="flex gap-3">
                    <AlertCircle className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5" />
                    <div className="text-sm text-blue-300">
                      <p className="font-medium mb-1">Demo Mode</p>
                      <p className="text-blue-400/80">
                        This generates synthetic 64-dimensional sensor time series data. In
                        production, you'd send real sensor readings from your robots.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Results Panel */}
          <div className="space-y-6">
            <div className="p-6 bg-dark-900 border border-dark-700 rounded-xl min-h-[600px]">
              <h2 className="text-2xl font-semibold text-white mb-6 flex items-center gap-2">
                <Sparkles className="w-6 h-6 text-purple-400" />
                Analysis Results
              </h2>

              {!result && !analyzeMutation.isPending && (
                <div className="flex flex-col items-center justify-center h-[500px] text-center space-y-4">
                  <div className="w-20 h-20 rounded-full bg-dark-800 flex items-center justify-center">
                    <Activity className="w-10 h-10 text-gray-600" />
                  </div>
                  <div>
                    <p className="text-gray-400 text-lg">Ready to analyze</p>
                    <p className="text-gray-500 text-sm mt-1">
                      Configure an incident and click "Run Analysis"
                    </p>
                  </div>
                </div>
              )}

              {analyzeMutation.isPending && (
                <div className="flex flex-col items-center justify-center h-[500px] space-y-4">
                  <Loader2 className="w-12 h-12 text-primary-400 animate-spin" />
                  <p className="text-gray-400">Processing incident data...</p>
                </div>
              )}

              {result && (
                <div className="space-y-6 animate-in fade-in duration-500">
                  {/* Status Badge */}
                  <div className="flex items-center justify-between">
                    <div
                      className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg ${
                        result.analysis.is_anomaly
                          ? 'bg-red-500/20 border border-red-500/30'
                          : 'bg-green-500/20 border border-green-500/30'
                      }`}
                    >
                      {result.analysis.is_anomaly ? (
                        <AlertCircle className="w-5 h-5 text-red-400" />
                      ) : (
                        <CheckCircle className="w-5 h-5 text-green-400" />
                      )}
                      <span
                        className={`font-medium ${
                          result.analysis.is_anomaly ? 'text-red-400' : 'text-green-400'
                        }`}
                      >
                        {result.analysis.is_anomaly ? 'Anomaly Detected' : 'Normal Operation'}
                      </span>
                    </div>
                  </div>

                  {/* Metrics */}
                  <div className="grid grid-cols-2 gap-4">
                    <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
                      <div className="text-sm text-gray-400 mb-1">Incident ID</div>
                      <div className="text-lg font-semibold text-white truncate">
                        {result.incident_id}
                      </div>
                    </div>
                    <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
                      <div className="text-sm text-gray-400 mb-1">Anomaly Score</div>
                      <div className="text-lg font-semibold text-white">
                        {formatPercentage(result.anomaly_score)}
                      </div>
                    </div>
                    <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
                      <div className="text-sm text-gray-400 mb-1">Confidence</div>
                      <div className="text-lg font-semibold text-white">
                        {formatPercentage(result.analysis.anomaly_confidence)}
                      </div>
                    </div>
                    <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
                      <div className="text-sm text-gray-400 mb-1">Similar Incidents</div>
                      <div className="text-lg font-semibold text-white">
                        {result.analysis.num_similar_incidents}
                      </div>
                    </div>
                  </div>

                  {/* Recommendation */}
                  <div className="p-4 bg-primary-500/10 border border-primary-500/20 rounded-lg">
                    <div className="text-sm font-medium text-primary-400 mb-2">
                      Recommendation
                    </div>
                    <p className="text-white">{result.analysis.recommendation}</p>
                  </div>

                  {/* Similar Incidents */}
                  {result.similar_incidents && result.similar_incidents.length > 0 && (
                    <div>
                      <div className="text-sm font-medium text-gray-400 mb-3">
                        Top Similar Incidents
                      </div>
                      <div className="space-y-2 max-h-64 overflow-y-auto scrollbar-thin">
                        {result.similar_incidents.slice(0, 5).map((incident: any) => (
                          <div
                            key={incident.incident_id}
                            className="p-3 bg-dark-800 border border-dark-700 rounded-lg"
                          >
                            <div className="flex items-center justify-between mb-2">
                              <span className="text-sm font-medium text-white">
                                {incident.incident_id}
                              </span>
                              <span className="text-xs text-gray-400">
                                {formatPercentage(incident.similarity_score)} match
                              </span>
                            </div>
                            <div className="flex items-center justify-between text-xs">
                              <span className={getEventTypeColor(incident.event_type)}>
                                {getEventTypeName(incident.event_type)}
                              </span>
                              <span className="text-gray-400">{incident.robot_id}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* CTA */}
            <div className="p-6 bg-gradient-to-br from-primary-900/30 to-purple-900/30 border border-primary-500/30 rounded-xl">
              <h3 className="text-lg font-semibold text-white mb-2">Like what you see?</h3>
              <p className="text-gray-300 text-sm mb-4">
                Get full access to dashboards, real-time monitoring, and advanced analytics.
              </p>
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors text-sm font-medium"
              >
                View Dashboard
                <ArrowLeft className="w-4 h-4 rotate-180" />
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
