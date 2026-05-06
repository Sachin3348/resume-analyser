import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { Loader2, ArrowLeft } from 'lucide-react'
import ScoreRing from '../components/ScoreRing'
import FeedbackList from '../components/FeedbackList'
import { getAnalysis } from '../api/client'

export default function ResultsPage() {
  const { analysisId } = useParams()
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let interval

    const fetchResult = async () => {
      try {
        const data = await getAnalysis(analysisId)
        setResult(data)

        if (data.status === 'completed' || data.status === 'failed') {
          setLoading(false)
          clearInterval(interval)
        }
      } catch (err) {
        setError('Failed to load analysis.')
        setLoading(false)
        clearInterval(interval)
      }
    }

    fetchResult()
    interval = setInterval(fetchResult, 2000) // Poll every 2s

    return () => clearInterval(interval)
  }, [analysisId])

  if (loading && !result) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center">
        <Loader2 className="w-10 h-10 animate-spin text-primary-600 mx-auto mb-4" />
        <p className="text-gray-600">Processing your analysis...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center">
        <p className="text-red-600">{error}</p>
        <Link to="/analyze" className="btn-primary mt-4 inline-block">Try Again</Link>
      </div>
    )
  }

  if (result?.status === 'pending' || result?.status === 'processing') {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center">
        <Loader2 className="w-10 h-10 animate-spin text-primary-600 mx-auto mb-4" />
        <p className="text-gray-600">Analysis is {result.status}... Please wait.</p>
      </div>
    )
  }

  if (result?.status === 'failed') {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center">
        <p className="text-red-600 mb-4">Analysis failed. Please try again.</p>
        <Link to="/analyze" className="btn-primary inline-block">Retry</Link>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <Link to="/analyze" className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-6">
        <ArrowLeft className="w-4 h-4" /> Back to Analyze
      </Link>

      <h1 className="text-2xl font-bold text-gray-900 mb-8">Analysis Results</h1>

      {/* Scores */}
      <div className="card mb-6">
        <div className="flex justify-center mb-6">
          <ScoreRing score={result.final_score} label="Final Score" size={150} />
        </div>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <ScoreRing score={result.keyword_score} label="Keywords" size={80} />
          <ScoreRing score={result.semantic_score} label="Relevance" size={80} />
          <ScoreRing score={result.ats_score} label="ATS" size={80} />
          <ScoreRing score={result.experience_score} label="Experience" size={80} />
          <ScoreRing score={result.skill_coverage_score} label="Skill Coverage" size={80} />
        </div>
      </div>

      {/* Feedback */}
      <div className="card">
        <FeedbackList
          suggestions={result.feedback}
          missingKeywords={result.missing_keywords}
        />
      </div>
    </div>
  )
}
