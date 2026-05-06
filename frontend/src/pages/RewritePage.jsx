import { useState } from 'react'
import { Loader2, ArrowRight, Sparkles } from 'lucide-react'
import { rewriteBullet } from '../api/client'

export default function RewritePage() {
  const [bullet, setBullet] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleRewrite = async () => {
    if (bullet.trim().length < 5) {
      setError('Bullet point must be at least 5 characters.')
      return
    }
    if (jobDescription.trim().length < 20) {
      setError('Job description must be at least 20 characters.')
      return
    }

    setError('')
    setLoading(true)
    setResult(null)

    try {
      const data = await rewriteBullet(bullet, jobDescription)
      setResult(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Rewrite failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Bullet Point Rewriter</h1>
      <p className="text-gray-600 mb-8">
        Transform weak resume bullets into impact-driven statements with action verbs and metrics.
      </p>

      <div className="space-y-6">
        <div className="card">
          <label className="block text-sm font-semibold text-gray-700 mb-2">Your Bullet Point</label>
          <textarea
            value={bullet}
            onChange={(e) => setBullet(e.target.value)}
            rows={3}
            placeholder="e.g., Responsible for managing the team's deployment pipeline..."
            className="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
          />
        </div>

        <div className="card">
          <label className="block text-sm font-semibold text-gray-700 mb-2">Job Description (for context)</label>
          <textarea
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            rows={5}
            placeholder="Paste the job description to align your bullet with relevant keywords..."
            className="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
          />
        </div>

        {error && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
            {error}
          </div>
        )}

        <button
          onClick={handleRewrite}
          disabled={loading}
          className="btn-primary flex items-center gap-2"
        >
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
          {loading ? 'Rewriting...' : 'Rewrite Bullet'}
        </button>

        {/* Result */}
        {result && (
          <div className="card space-y-4">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-primary-600" />
              Rewritten
            </h2>

            {/* Before / After */}
            <div className="grid md:grid-cols-2 gap-4">
              <div className="p-4 bg-red-50 border border-red-100 rounded-lg">
                <p className="text-xs font-semibold text-red-600 mb-1">ORIGINAL</p>
                <p className="text-sm text-gray-800">{result.original}</p>
              </div>
              <div className="p-4 bg-green-50 border border-green-100 rounded-lg">
                <p className="text-xs font-semibold text-green-600 mb-1">IMPROVED</p>
                <p className="text-sm text-gray-800">{result.rewritten}</p>
              </div>
            </div>

            {/* Improvements */}
            {result.improvements?.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-gray-500 mb-2">IMPROVEMENTS MADE</p>
                <ul className="space-y-1">
                  {result.improvements.map((imp, i) => (
                    <li key={i} className="flex items-center gap-2 text-sm text-gray-700">
                      <ArrowRight className="w-3 h-3 text-primary-500" />
                      {imp}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
