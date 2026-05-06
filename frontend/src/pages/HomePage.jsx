import { Link } from 'react-router-dom'
import { BarChart3, PenTool, Zap, Shield, Target, TrendingUp } from 'lucide-react'

const features = [
  { icon: Target, title: 'ATS Score', desc: 'Check how well your resume passes Applicant Tracking Systems.' },
  { icon: Zap, title: 'Keyword Match', desc: 'See which job description keywords are missing from your resume.' },
  { icon: TrendingUp, title: 'Semantic Analysis', desc: 'AI-powered relevance scoring using sentence embeddings.' },
  { icon: Shield, title: 'Formatting Check', desc: 'Identify formatting issues that confuse ATS parsers.' },
  { icon: PenTool, title: 'Bullet Rewriter', desc: 'Transform weak bullet points into impact-driven statements.' },
  { icon: BarChart3, title: 'Score Tracking', desc: 'Track improvement over multiple resume versions.' },
]

export default function HomePage() {
  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white">
        <div className="max-w-7xl mx-auto px-4 py-20 text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-4">
            Land More Interviews with an ATS-Optimized Resume
          </h1>
          <p className="text-lg text-primary-100 max-w-2xl mx-auto mb-8">
            Upload your resume, paste the job description, and get an instant AI-powered
            analysis with actionable feedback to improve your match score.
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link to="/analyze" className="bg-white text-primary-700 px-8 py-3 rounded-lg font-semibold hover:bg-primary-50 transition-colors">
              Analyze My Resume
            </Link>
            <Link to="/rewrite" className="border border-primary-300 text-white px-8 py-3 rounded-lg font-medium hover:bg-primary-700 transition-colors">
              Rewrite Bullets
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-7xl mx-auto px-4 py-16">
        <h2 className="text-2xl font-bold text-center text-gray-900 mb-12">
          Everything you need to beat the ATS
        </h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card hover:shadow-md transition-shadow">
              <Icon className="w-8 h-8 text-primary-600 mb-3" />
              <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
              <p className="text-sm text-gray-600">{desc}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
