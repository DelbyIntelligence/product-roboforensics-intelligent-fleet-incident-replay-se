import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, Filter, AlertTriangle, Activity } from 'lucide-react'
import { api } from '@/lib/api'
import { getEventTypeName, getEventTypeColor, formatTimestamp, getAnomalyBadgeColor } from '@/lib/utils'

export default function Incidents() {
  const [searchQuery, setSearchQuery] = useState('')
  const [filterType, setFilterType] = useState<string>('all')

  const { data: _stats } = useQuery({
    queryKey: ['database-stats'],
    queryFn: api.getDatabaseStats,
    refetchInterval: 10000,
  })

  // Mock incident list (in production, this would be a paginated API call)
  const mockIncidents = Array.from({ length: 20 }, (_, i) => ({
    incident_id: `INC-${String(i + 1).padStart(6, '0')}`,
    event_type: i % 10,
    robot_id: `ROBOT-${Math.floor(Math.random() * 50) + 1}`,
    timestamp: new Date(Date.now() - Math.random() * 7 * 24 * 60 * 60 * 1000).toISOString(),
    anomaly_score: Math.random(),
    similarity_score: Math.random() * 0.5 + 0.5,
  }))

  const filteredIncidents = mockIncidents.filter((incident) => {
    const matchesSearch =
      incident.incident_id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      incident.robot_id.toLowerCase().includes(searchQuery.toLowerCase())

    const matchesFilter =
      filterType === 'all' ||
      (filterType === 'anomaly' && incident.anomaly_score > 0.5) ||
      (filterType === 'normal' && incident.anomaly_score <= 0.5)

    return matchesSearch && matchesFilter
  })

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white">Incident Explorer</h1>
        <p className="mt-2 text-gray-400">
          Search and analyze historical incidents
        </p>
      </div>

      {/* Controls */}
      <div className="flex flex-col sm:flex-row gap-4">
        {/* Search */}
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="Search by incident ID or robot ID..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 bg-dark-900 border border-dark-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-primary-500"
          />
        </div>

        {/* Filter */}
        <div className="flex items-center gap-2">
          <Filter className="w-5 h-5 text-gray-400" />
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="px-4 py-2 bg-dark-900 border border-dark-700 rounded-lg text-white focus:outline-none focus:border-primary-500"
          >
            <option value="all">All Incidents</option>
            <option value="anomaly">Anomalies Only</option>
            <option value="normal">Normal Only</option>
          </select>
        </div>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-4 bg-dark-900 border border-dark-700 rounded-lg">
          <div className="flex items-center gap-3">
            <Activity className="w-5 h-5 text-blue-400" />
            <div>
              <div className="text-2xl font-bold text-white">{filteredIncidents.length}</div>
              <div className="text-sm text-gray-400">Total Results</div>
            </div>
          </div>
        </div>
        <div className="p-4 bg-dark-900 border border-dark-700 rounded-lg">
          <div className="flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 text-red-400" />
            <div>
              <div className="text-2xl font-bold text-white">
                {filteredIncidents.filter(i => i.anomaly_score > 0.5).length}
              </div>
              <div className="text-sm text-gray-400">Anomalies</div>
            </div>
          </div>
        </div>
        <div className="p-4 bg-dark-900 border border-dark-700 rounded-lg">
          <div className="flex items-center gap-3">
            <Activity className="w-5 h-5 text-green-400" />
            <div>
              <div className="text-2xl font-bold text-white">
                {new Set(filteredIncidents.map(i => i.robot_id)).size}
              </div>
              <div className="text-sm text-gray-400">Robots Affected</div>
            </div>
          </div>
        </div>
      </div>

      {/* Incidents List */}
      <div className="bg-dark-900 border border-dark-700 rounded-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-dark-800 border-b border-dark-700">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                  Incident ID
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                  Event Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                  Robot
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                  Timestamp
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                  Anomaly Score
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                  Status
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-dark-700">
              {filteredIncidents.map((incident) => (
                <tr
                  key={incident.incident_id}
                  className="hover:bg-dark-800 transition-colors cursor-pointer"
                >
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-medium text-white">
                      {incident.incident_id}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className={`text-sm font-medium ${getEventTypeColor(incident.event_type)}`}>
                      {getEventTypeName(incident.event_type)}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-300">{incident.robot_id}</div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-400">
                      {formatTimestamp(incident.timestamp)}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-white">
                      {(incident.anomaly_score * 100).toFixed(1)}%
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span
                      className={`px-2 py-1 text-xs font-medium rounded-full border ${getAnomalyBadgeColor(incident.anomaly_score)}`}
                    >
                      {incident.anomaly_score > 0.5 ? 'Anomaly' : 'Normal'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {filteredIncidents.length === 0 && (
          <div className="flex items-center justify-center h-32 text-gray-500">
            No incidents found
          </div>
        )}
      </div>
    </div>
  )
}
