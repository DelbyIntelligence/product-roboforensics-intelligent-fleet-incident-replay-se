import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { Play, Upload, Search as SearchIcon } from 'lucide-react'
import { api, IncidentData, SearchResult } from '@/lib/api'
import { getEventTypeName, getEventTypeColor, formatPercentage } from '@/lib/utils'
import ErrorMessage from '@/components/ErrorMessage'

export default function Analysis() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [searchIncidentId, setSearchIncidentId] = useState('')
  const [analysisResult, setAnalysisResult] = useState<any>(null)
  const [searchResults, setSearchResults] = useState<SearchResult[]>([])

  // Analyze mutation
  const analyzeMutation = useMutation({
    mutationFn: api.analyzeIncident,
    onSuccess: (data) => {
      setAnalysisResult(data)
    },
  })

  // Search mutation
  const searchMutation = useMutation({
    mutationFn: ({ incidentId, topK }: { incidentId: string; topK: number }) =>
      api.searchIncidents(incidentId, topK, 0.5),
    onSuccess: (data) => {
      setSearchResults(data)
    },
  })

  const handleAnalyze = () => {
    // Generate synthetic incident data for demo
    const syntheticData: IncidentData = {
      sensor_data: Array.from({ length: 200 }, () =>
        Array.from({ length: 64 }, () => Math.random() * 2 - 1)
      ),
      event_type: Math.floor(Math.random() * 10),
      robot_id: `ROBOT-${Math.floor(Math.random() * 50) + 1}`,
      timestamp: new Date().toISOString(),
      metadata: { source: 'manual_analysis' },
    }

    analyzeMutation.mutate(syntheticData)
  }

  const handleSearch = () => {
    if (searchIncidentId.trim()) {
      searchMutation.mutate({ incidentId: searchIncidentId, topK: 10 })
    }
  }

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Incident Analysis</h1>
        <p className="mt-2 text-gray-400">
          Analyze incidents and search for similar patterns
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Analyze Section */}
        <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg space-y-4">
          <h2 className="text-xl font-semibold text-white">Analyze New Incident</h2>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-400 mb-2">
                Upload Sensor Data (JSON)
              </label>
              <div className="flex items-center gap-2">
                <input
                  type="file"
                  accept=".json"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  className="hidden"
                  id="file-upload"
                />
                <label
                  htmlFor="file-upload"
                  className="flex-1 px-4 py-2 bg-dark-800 border border-dark-700 rounded-lg text-gray-400 cursor-pointer hover:bg-dark-700 transition-colors flex items-center gap-2"
                >
                  <Upload className="w-4 h-4" />
                  {selectedFile ? selectedFile.name : 'Choose file'}
                </label>
              </div>
            </div>

            <button
              onClick={handleAnalyze}
              disabled={analyzeMutation.isPending}
              className="w-full px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-dark-700 disabled:text-gray-500 text-white rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              <Play className="w-4 h-4" />
              {analyzeMutation.isPending ? 'Analyzing...' : 'Analyze Incident'}
            </button>
          </div>

          {analysisResult && (
            <div className="mt-6 p-4 bg-dark-800 border border-dark-700 rounded-lg space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">Incident ID</span>
                <span className="text-sm font-medium text-white">
                  {analysisResult.incident_id}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">Anomaly Score</span>
                <span className="text-sm font-medium text-white">
                  {formatPercentage(analysisResult.anomaly_score)}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">Status</span>
                <span
                  className={`text-sm font-medium ${
                    analysisResult.analysis.is_anomaly ? 'text-red-400' : 'text-green-400'
                  }`}
                >
                  {analysisResult.analysis.is_anomaly ? 'Anomaly' : 'Normal'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-400">Recommendation</span>
                <span className="text-sm font-medium text-white">
                  {analysisResult.analysis.recommendation}
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Search Section */}
        <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg space-y-4">
          <h2 className="text-xl font-semibold text-white">Search Similar Incidents</h2>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-400 mb-2">
                Incident ID
              </label>
              <input
                type="text"
                value={searchIncidentId}
                onChange={(e) => setSearchIncidentId(e.target.value)}
                placeholder="INC-000001"
                className="w-full px-4 py-2 bg-dark-800 border border-dark-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-primary-500"
              />
            </div>

            <button
              onClick={handleSearch}
              disabled={searchMutation.isPending || !searchIncidentId.trim()}
              className="w-full px-4 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-dark-700 disabled:text-gray-500 text-white rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              <SearchIcon className="w-4 h-4" />
              {searchMutation.isPending ? 'Searching...' : 'Search'}
            </button>
          </div>

          {searchResults.length > 0 && (
            <div className="mt-6 space-y-2 max-h-96 overflow-y-auto scrollbar-thin">
              {searchResults.map((result) => (
                <div
                  key={result.incident_id}
                  className="p-3 bg-dark-800 border border-dark-700 rounded-lg"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-white">
                      {result.incident_id}
                    </span>
                    <span className="text-xs text-gray-400">
                      {formatPercentage(result.similarity_score)} match
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-xs">
                    <span className={getEventTypeColor(result.event_type)}>
                      {getEventTypeName(result.event_type)}
                    </span>
                    <span className="text-gray-400">{result.robot_id}</span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {searchMutation.isError && (
            <ErrorMessage
              title="Search Failed"
              message="Incident not found or unable to connect to the server."
              onRetry={() => handleSearch()}
              className="mt-4"
            />
          )}

          {analyzeMutation.isError && (
            <ErrorMessage
              title="Analysis Failed"
              message="Unable to analyze incident. Please check your connection and try again."
              onRetry={() => handleAnalyze()}
              className="mt-4"
            />
          )}
        </div>
      </div>
    </div>
  )
}
