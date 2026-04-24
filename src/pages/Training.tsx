import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import { TrendingUp, Zap, Clock, Target } from 'lucide-react'

// Mock training metrics
const mockTrainingData = Array.from({ length: 50 }, (_, i) => ({
  epoch: i + 1,
  train_loss: 2.5 * Math.exp(-i / 20) + 0.1 + Math.random() * 0.1,
  val_loss: 2.6 * Math.exp(-i / 20) + 0.15 + Math.random() * 0.15,
  accuracy: 0.5 + 0.4 * (1 - Math.exp(-i / 15)) + Math.random() * 0.05,
}))

export default function Training() {
  const metrics = [
    {
      name: 'Training Loss',
      value: '0.123',
      icon: TrendingUp,
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10',
    },
    {
      name: 'Validation Loss',
      value: '0.145',
      icon: Target,
      color: 'text-purple-400',
      bgColor: 'bg-purple-500/10',
    },
    {
      name: 'Accuracy',
      value: '94.2%',
      icon: Zap,
      color: 'text-green-400',
      bgColor: 'bg-green-500/10',
    },
    {
      name: 'Epoch',
      value: '50/100',
      icon: Clock,
      color: 'text-orange-400',
      bgColor: 'bg-orange-500/10',
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Training Monitor</h1>
        <p className="mt-2 text-gray-400">
          Real-time model training metrics and performance
        </p>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map((metric) => (
          <div
            key={metric.name}
            className="p-6 bg-dark-900 border border-dark-700 rounded-lg"
          >
            <div className="flex items-center justify-between">
              <div className={`p-3 rounded-lg ${metric.bgColor}`}>
                <metric.icon className={`w-6 h-6 ${metric.color}`} />
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold text-white">{metric.value}</div>
                <div className="text-sm text-gray-400">{metric.name}</div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Training Progress */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg">
        <h2 className="text-xl font-semibold text-white mb-4">Training Progress</h2>
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={mockTrainingData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="epoch" stroke="#64748b" label={{ value: 'Epoch', position: 'insideBottom', offset: -5 }} />
            <YAxis stroke="#64748b" label={{ value: 'Loss', angle: -90, position: 'insideLeft' }} />
            <Tooltip
              contentStyle={{
                backgroundColor: '#1e293b',
                border: '1px solid #334155',
                borderRadius: '8px',
              }}
            />
            <Legend />
            <Line
              type="monotone"
              dataKey="train_loss"
              stroke="#3b82f6"
              strokeWidth={2}
              name="Training Loss"
              dot={false}
            />
            <Line
              type="monotone"
              dataKey="val_loss"
              stroke="#8b5cf6"
              strokeWidth={2}
              name="Validation Loss"
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Accuracy */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg">
        <h2 className="text-xl font-semibold text-white mb-4">Accuracy</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={mockTrainingData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="epoch" stroke="#64748b" />
            <YAxis stroke="#64748b" domain={[0, 1]} />
            <Tooltip
              contentStyle={{
                backgroundColor: '#1e293b',
                border: '1px solid #334155',
                borderRadius: '8px',
              }}
            />
            <Line
              type="monotone"
              dataKey="accuracy"
              stroke="#10b981"
              strokeWidth={2}
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Training Configuration */}
      <div className="p-6 bg-dark-900 border border-dark-700 rounded-lg">
        <h2 className="text-xl font-semibold text-white mb-4">Configuration</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <h3 className="text-sm font-medium text-gray-400 mb-2">Model Parameters</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-400">d_model:</span>
                <span className="text-white">256</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">num_heads:</span>
                <span className="text-white">8</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">num_layers:</span>
                <span className="text-white">6</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">embedding_dim:</span>
                <span className="text-white">128</span>
              </div>
            </div>
          </div>
          <div>
            <h3 className="text-sm font-medium text-gray-400 mb-2">Training Parameters</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-400">batch_size:</span>
                <span className="text-white">32</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">learning_rate:</span>
                <span className="text-white">1e-4</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">optimizer:</span>
                <span className="text-white">AdamW</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">scheduler:</span>
                <span className="text-white">CosineAnnealing</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
