import { Link } from 'react-router-dom'
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  ChevronRight,
  Code,
  Database,
  PlayCircle,
  Search,
  Sparkles,
  Zap,
} from 'lucide-react'
import ThemeToggle from '@/components/ThemeToggle'

export default function Landing() {
  const features = [
    {
      icon: Activity,
      title: 'Real-Time Monitoring',
      description: 'Stream fleet incidents as they happen with WebSocket integration. Monitor thousands of robots simultaneously.',
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10',
    },
    {
      icon: Search,
      title: 'Semantic Search',
      description: 'Find similar incidents using transformer-based embeddings. No more manual log parsing.',
      color: 'text-purple-400',
      bgColor: 'bg-purple-500/10',
    },
    {
      icon: AlertTriangle,
      title: 'Anomaly Detection',
      description: 'ML-powered anomaly detection identifies critical issues before they escalate.',
      color: 'text-red-400',
      bgColor: 'bg-red-500/10',
    },
    {
      icon: BarChart3,
      title: 'Advanced Analytics',
      description: 'Visualize fleet health with interactive dashboards and training metrics.',
      color: 'text-green-400',
      bgColor: 'bg-green-500/10',
    },
    {
      icon: Database,
      title: 'Vector Database',
      description: 'High-performance FAISS-backed storage for fast similarity search at scale.',
      color: 'text-yellow-400',
      bgColor: 'bg-yellow-500/10',
    },
    {
      icon: Code,
      title: 'Developer-First API',
      description: 'RESTful API with comprehensive docs. Integrate in minutes, not days.',
      color: 'text-cyan-400',
      bgColor: 'bg-cyan-500/10',
    },
  ]

  const pricingTiers = [
    {
      name: 'Starter',
      price: '$99',
      period: '/month',
      description: 'Perfect for small fleets',
      features: [
        'Up to 50 robots',
        '10K incidents/month',
        'Basic analytics',
        'Email support',
        '7-day data retention',
      ],
      cta: 'Start Free Trial',
      highlighted: false,
    },
    {
      name: 'Professional',
      price: '$499',
      period: '/month',
      description: 'For growing operations',
      features: [
        'Up to 500 robots',
        '100K incidents/month',
        'Advanced analytics',
        'Priority support',
        '90-day data retention',
        'Custom models',
      ],
      cta: 'Get Started',
      highlighted: true,
    },
    {
      name: 'Enterprise',
      price: 'Custom',
      period: '',
      description: 'For large-scale deployments',
      features: [
        'Unlimited robots',
        'Unlimited incidents',
        'White-label solution',
        '24/7 dedicated support',
        'Unlimited retention',
        'On-premise deployment',
        'Custom integrations',
      ],
      cta: 'Contact Sales',
      highlighted: false,
    },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-950 via-dark-900 to-dark-950">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-dark-900/80 backdrop-blur-lg border-b border-dark-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <span className="text-xl font-bold text-white">RoboForensics</span>
            </div>
            <div className="flex items-center gap-6">
              <Link to="/docs" className="text-gray-400 hover:text-white transition-colors">
                Docs
              </Link>
              <Link to="/playground" className="text-gray-400 hover:text-white transition-colors">
                Playground
              </Link>
              <ThemeToggle />
              <Link
                to="/dashboard"
                className="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors"
              >
                Dashboard
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center space-y-8">
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary-500/10 border border-primary-500/20 rounded-full text-primary-400 text-sm">
              <Sparkles className="w-4 h-4" />
              <span>Powered by transformer-based ML</span>
            </div>
            <h1 className="text-5xl md:text-7xl font-bold text-white leading-tight">
              Intelligent Fleet
              <br />
              <span className="bg-gradient-to-r from-primary-400 to-purple-500 bg-clip-text text-transparent">
                Incident Analysis
              </span>
            </h1>
            <p className="text-xl text-gray-400 max-w-3xl mx-auto">
              Replay, analyze, and search production robotics incidents with semantic understanding.
              Find patterns instantly with AI-powered embeddings.
            </p>
            <div className="flex items-center justify-center gap-4 pt-4">
              <Link
                to="/playground"
                className="px-8 py-3 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors flex items-center gap-2 text-lg font-medium"
              >
                <PlayCircle className="w-5 h-5" />
                Try Demo
              </Link>
              <Link
                to="/docs"
                className="px-8 py-3 bg-dark-800 hover:bg-dark-700 text-white rounded-lg transition-colors flex items-center gap-2 text-lg font-medium border border-dark-700"
              >
                <BookOpen className="w-5 h-5" />
                Read Docs
              </Link>
            </div>
          </div>

          {/* Hero Image/Demo */}
          <div className="mt-20 relative">
            <div className="absolute inset-0 bg-gradient-to-t from-dark-950 via-transparent to-transparent z-10"></div>
            <div className="relative overflow-hidden rounded-2xl border border-dark-700 bg-dark-900 shadow-2xl">
              <div className="aspect-video bg-gradient-to-br from-dark-800 to-dark-900 flex items-center justify-center">
                <div className="text-center space-y-4">
                  <Activity className="w-20 h-20 text-primary-400 mx-auto animate-pulse-slow" />
                  <p className="text-gray-400">Interactive Dashboard Preview</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center space-y-4 mb-16">
            <h2 className="text-4xl font-bold text-white">Everything You Need</h2>
            <p className="text-xl text-gray-400">
              Built for production robotics teams who need visibility
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature) => (
              <div
                key={feature.title}
                className="p-6 bg-dark-900 border border-dark-700 rounded-xl hover:border-primary-500/50 transition-all group"
              >
                <div className={`inline-flex p-3 rounded-lg ${feature.bgColor} mb-4`}>
                  <feature.icon className={`w-6 h-6 ${feature.color}`} />
                </div>
                <h3 className="text-xl font-semibold text-white mb-2">{feature.title}</h3>
                <p className="text-gray-400">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-dark-900/50">
        <div className="max-w-7xl mx-auto">
          <div className="text-center space-y-4 mb-16">
            <h2 className="text-4xl font-bold text-white">Simple, Transparent Pricing</h2>
            <p className="text-xl text-gray-400">
              Choose the plan that fits your fleet size
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {pricingTiers.map((tier) => (
              <div
                key={tier.name}
                className={`p-8 rounded-xl border ${
                  tier.highlighted
                    ? 'bg-gradient-to-b from-primary-900/20 to-dark-900 border-primary-500'
                    : 'bg-dark-900 border-dark-700'
                } ${tier.highlighted ? 'scale-105' : ''}`}
              >
                {tier.highlighted && (
                  <div className="inline-flex px-3 py-1 bg-primary-500 text-white text-xs font-medium rounded-full mb-4">
                    Most Popular
                  </div>
                )}
                <h3 className="text-2xl font-bold text-white mb-2">{tier.name}</h3>
                <p className="text-gray-400 mb-6">{tier.description}</p>
                <div className="mb-6">
                  <span className="text-4xl font-bold text-white">{tier.price}</span>
                  <span className="text-gray-400">{tier.period}</span>
                </div>
                <ul className="space-y-3 mb-8">
                  {tier.features.map((feature) => (
                    <li key={feature} className="flex items-center gap-2 text-gray-300">
                      <ChevronRight className="w-4 h-4 text-primary-400" />
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>
                <button
                  className={`w-full px-6 py-3 rounded-lg font-medium transition-colors ${
                    tier.highlighted
                      ? 'bg-primary-600 hover:bg-primary-700 text-white'
                      : 'bg-dark-800 hover:bg-dark-700 text-white border border-dark-700'
                  }`}
                >
                  {tier.cta}
                </button>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          <div className="p-12 bg-gradient-to-br from-primary-900/30 to-purple-900/30 border border-primary-500/30 rounded-2xl text-center space-y-6">
            <Zap className="w-16 h-16 text-primary-400 mx-auto" />
            <h2 className="text-4xl font-bold text-white">Ready to Get Started?</h2>
            <p className="text-xl text-gray-300">
              Join robotics teams using RoboForensics to monitor and analyze their fleets
            </p>
            <Link
              to="/playground"
              className="inline-flex items-center gap-2 px-8 py-3 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors text-lg font-medium"
            >
              Try the Playground
              <ChevronRight className="w-5 h-5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-dark-700 py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
                <Activity className="w-5 h-5 text-white" />
              </div>
              <span className="text-gray-400">RoboForensics v1.0.0</span>
            </div>
            <div className="flex items-center gap-2 text-gray-400">
              <span>Built with</span>
              <span className="text-primary-400">❤</span>
              <span>by</span>
              <a
                href="https://delby.ai"
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary-400 hover:text-primary-300 transition-colors font-medium"
              >
                Delby AI
              </a>
            </div>
            <div className="flex items-center gap-6 text-gray-400">
              <Link to="/docs" className="hover:text-white transition-colors">
                Documentation
              </Link>
              <a
                href="https://github.com/delby-ai"
                target="_blank"
                rel="noopener noreferrer"
                className="hover:text-white transition-colors"
              >
                GitHub
              </a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}
