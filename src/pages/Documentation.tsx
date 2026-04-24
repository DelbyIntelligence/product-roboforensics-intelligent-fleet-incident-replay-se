import { BookOpen, Code, Database, Zap } from 'lucide-react'

export default function Documentation() {
  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Documentation</h1>
        <p className="mt-2 text-gray-400">
          Complete guide to RoboForensics API and ML model
        </p>
      </div>

      {/* Quick Start */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg space-y-4">
        <div className="flex items-center gap-3">
          <Zap className="w-6 h-6 text-primary-400" />
          <h2 className="text-xl font-semibold text-white">Quick Start</h2>
        </div>
        <div className="space-y-3 text-gray-300">
          <p>RoboForensics provides intelligent incident analysis for robot fleets using transformer-based embeddings.</p>
          <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
            <pre className="text-sm text-gray-300 overflow-x-auto">
              <code>{`# 1. Generate training data
python python/data/generate_data.py --num_incidents 1000

# 2. Train the model
python python/train.py --num_epochs 100

# 3. Start inference server
python python/inference.py --port 8000

# 4. Start frontend
npm install && npm run dev`}</code>
            </pre>
          </div>
        </div>
      </div>

      {/* API Reference */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg space-y-4">
        <div className="flex items-center gap-3">
          <Code className="w-6 h-6 text-primary-400" />
          <h2 className="text-xl font-semibold text-white">API Reference</h2>
        </div>

        <div className="space-y-4">
          <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <span className="px-2 py-1 bg-green-500/20 text-green-400 rounded text-xs font-medium">POST</span>
              <code className="text-sm text-primary-400">/api/analyze</code>
            </div>
            <p className="text-sm text-gray-400 mb-3">Analyze a new incident and find similar patterns</p>
            <div className="space-y-2">
              <div className="text-sm text-gray-300">Request Body:</div>
              <pre className="text-xs text-gray-400 bg-dark-950 p-3 rounded overflow-x-auto">
{`{
  "sensor_data": [[0.1, 0.2, ...], ...],
  "event_type": 0,
  "robot_id": "ROBOT-42",
  "timestamp": "2024-03-15T14:30:00Z"
}`}
              </pre>
            </div>
          </div>

          <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <span className="px-2 py-1 bg-green-500/20 text-green-400 rounded text-xs font-medium">POST</span>
              <code className="text-sm text-primary-400">/api/search</code>
            </div>
            <p className="text-sm text-gray-400 mb-3">Search for similar incidents by ID</p>
            <div className="space-y-2">
              <div className="text-sm text-gray-300">Request Body:</div>
              <pre className="text-xs text-gray-400 bg-dark-950 p-3 rounded overflow-x-auto">
{`{
  "query_incident_id": "INC-000123",
  "top_k": 10,
  "similarity_threshold": 0.5
}`}
              </pre>
            </div>
          </div>

          <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <span className="px-2 py-1 bg-blue-500/20 text-blue-400 rounded text-xs font-medium">GET</span>
              <code className="text-sm text-primary-400">/api/database/stats</code>
            </div>
            <p className="text-sm text-gray-400">Get fleet-wide incident statistics</p>
          </div>

          <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <span className="px-2 py-1 bg-purple-500/20 text-purple-400 rounded text-xs font-medium">WS</span>
              <code className="text-sm text-primary-400">/ws</code>
            </div>
            <p className="text-sm text-gray-400">WebSocket endpoint for real-time incident monitoring</p>
          </div>
        </div>
      </div>

      {/* Model Architecture */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg space-y-4">
        <div className="flex items-center gap-3">
          <Database className="w-6 h-6 text-primary-400" />
          <h2 className="text-xl font-semibold text-white">Model Architecture</h2>
        </div>

        <div className="space-y-3 text-gray-300">
          <p>Transformer-based incident embedding model with supervised contrastive learning:</p>
          <ul className="list-disc list-inside space-y-2 ml-4">
            <li>Input: 64-dimensional sensor time series (velocity, acceleration, motor currents, etc.)</li>
            <li>6-layer transformer encoder with 8 attention heads</li>
            <li>CLS token pooling for sequence representation</li>
            <li>128-dimensional output embeddings</li>
            <li>Dual-task learning: contrastive loss + anomaly detection</li>
          </ul>

          <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg mt-4">
            <h3 className="text-sm font-medium text-gray-300 mb-3">Event Types</h3>
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-red-400"></div>
                <span className="text-gray-400">Collision</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-yellow-400"></div>
                <span className="text-gray-400">Software Error</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-orange-400"></div>
                <span className="text-gray-400">Hardware Failure</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-blue-400"></div>
                <span className="text-gray-400">Network Timeout</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-purple-400"></div>
                <span className="text-gray-400">Battery Critical</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-red-500"></div>
                <span className="text-gray-400">Motor Overheating</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Deployment */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg space-y-4">
        <div className="flex items-center gap-3">
          <BookOpen className="w-6 h-6 text-primary-400" />
          <h2 className="text-xl font-semibold text-white">Deployment</h2>
        </div>

        <div className="space-y-3 text-gray-300">
          <p>Deploy using Docker Compose:</p>
          <div className="p-4 bg-dark-800 border border-dark-700 rounded-lg">
            <pre className="text-sm text-gray-300 overflow-x-auto">
              <code>{`docker-compose up -d

# Or build manually:
docker build -t roboforensics-api ./python
docker build -t roboforensics-frontend .

docker run -p 8000:8000 roboforensics-api
docker run -p 3000:3000 roboforensics-frontend`}</code>
            </pre>
          </div>
        </div>
      </div>
    </div>
  )
}
