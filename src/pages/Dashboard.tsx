import { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Activity, AlertTriangle, Server, TrendingUp } from 'lucide-react'
import { api, wsClient } from '@/lib/api'
import { formatPercentage, getEventTypeName } from '@/lib/utils'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import LoadingSpinner from '@/components/LoadingSpinner'
import ErrorMessage from '@/components/ErrorMessage'

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316']

export default function Dashboard() {
  const [realtimeIncidents, setRealtimeIncidents] = useState<any[]>([])
  const [incidentHistory, setIncidentHistory] = useState<any[]>([])

  // Fetch database stats
  const { data: stats, isLoading, isError, refetch } = useQuery({
    queryKey: ['database-stats'],
    queryFn: api.getDatabaseStats,
    refetchInterval: 5000,
  })

  // WebSocket connection for real-time updates
  useEffect(() => {
    wsClient.connect((data) => {
      if (data.type === 'new_incident' || data.type === 'simulated_incident') {
        setRealtimeIncidents((prev) => [data, ...prev].slice(0, 10))

        // Add to history
        setIncidentHistory((prev) => {
          const timestamp = new Date().getTime()
          const newEntry = { time: timestamp, count: 1 }

          // Aggregate by minute
          const minuteAgo = timestamp - 60000
          const filtered = prev.filter(item => item.time > minuteAgo)

          return [...filtered, newEntry].slice(-20)
        })
      }
    })

    // Ping to keep connection alive
    const pingInterval = setInterval(() => {
      wsClient.ping()
    }, 30000)

    return () => {
      clearInterval(pingInterval)
      wsClient.disconnect()
    }
  }, [])

  const statsCards = [
    {
      name: 'Total Incidents',
      value: stats?.total_incidents || 0,
      icon: Activity,
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10',
    },
    {
      name: 'Anomaly Rate',
      value: stats ? formatPercentage(stats.anomaly_rate) : '0%',
      icon: AlertTriangle,
      color: 'text-red-400',
      bgColor: 'bg-red-500/10',
    },
    {
      name: 'Robots Monitored',
      value: stats?.robots_monitored || 0,
      icon: Server,
      color: 'text-green-400',
      bgColor: 'bg-green-500/10',
    },
    {
      name: 'Real-time Events',
      value: realtimeIncidents.length,
      icon: TrendingUp,
      color: 'text-purple-400',
      bgColor: 'bg-purple-500/10',
    },
  ]

  // Prepare event type distribution data for pie chart
  const eventTypeData = stats?.event_type_distribution
    ? Object.entries(stats.event_type_distribution).map(([type, count]) => ({
        name: getEventTypeName(parseInt(type)),
        value: count,
      }))
    : []

  // Prepare incident history data for line chart
  const historyData = incidentHistory.map((item, idx) => ({
    name: `T-${incidentHistory.length - idx}`,
    incidents: item.count,
  }))

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <LoadingSpinner size="lg" text="Loading dashboard..." />
      </div>
    )
  }

  if (isError) {
    return (
      <div className="flex items-center justify-center h-screen p-6">
        <ErrorMessage
          title="Failed to Load Dashboard"
          message="Unable to connect to the API server. Make sure the inference server is running."
          onRetry={() => refetch()}
        />
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white">Fleet Dashboard</h1>
        <p className="mt-2 text-gray-400">
          Real-time incident monitoring and analytics
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {statsCards.map((stat) => (
          <div
            key={stat.name}
            className="p-6 bg-dark-900 border border-dark-700 rounded-lg"
          >
            <div className="flex items-center justify-between">
              <div className={`p-3 rounded-lg ${stat.bgColor}`}>
                <stat.icon className={`w-6 h-6 ${stat.color}`} />
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold text-white">{stat.value}</div>
                <div className="text-sm text-gray-400">{stat.name}</div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Incident History */}
        <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg">
          <h2 className="text-xl font-semibold text-white mb-4">Incident Activity</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={historyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="name" stroke="#64748b" />
              <YAxis stroke="#64748b" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #334155',
                  borderRadius: '8px',
                }}
              />
              <Line
                type="monotone"
                dataKey="incidents"
                stroke="#3b82f6"
                strokeWidth={2}
                dot={{ fill: '#3b82f6' }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Event Type Distribution */}
        <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg">
          <h2 className="text-xl font-semibold text-white mb-4">Event Distribution</h2>
          {eventTypeData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={eventTypeData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) =>
                    `${name}: ${(percent * 100).toFixed(0)}%`
                  }
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {eventTypeData.map((_entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: '1px solid #334155',
                    borderRadius: '8px',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-[300px] text-gray-500">
              No data available
            </div>
          )}
        </div>
      </div>

      {/* Real-time Incidents */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-white">Real-time Incidents</h2>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></div>
            <span className="text-sm text-gray-400">Live</span>
          </div>
        </div>
        {realtimeIncidents.length > 0 ? (
          <div className="space-y-2">
            {realtimeIncidents.map((incident, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between p-3 bg-dark-800 border border-dark-700 rounded-lg"
              >
                <div className="flex items-center gap-3">
                  <AlertTriangle className="w-5 h-5 text-yellow-400" />
                  <div>
                    <div className="text-sm font-medium text-white">
                      {incident.incident_id}
                    </div>
                    <div className="text-xs text-gray-400">
                      Robot: {incident.robot_id || 'Unknown'}
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-sm font-medium text-white">
                    Anomaly: {(incident.anomaly_score * 100).toFixed(1)}%
                  </div>
                  <div className="text-xs text-gray-400">
                    {new Date(incident.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="flex items-center justify-center h-32 text-gray-500">
            Waiting for incidents...
          </div>
        )}
      </div>
    </div>
  )
}
