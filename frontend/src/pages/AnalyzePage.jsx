import { useState } from 'react'
import { Loader2, BarChart3 } from 'lucide-react'
import FileUpload from '../components/FileUpload'
import ScoreRing from '../components/ScoreRing'
import FeedbackList from '../components/FeedbackList'
import { analyzeResumeDirect } from '../api/client'

export default function AnalyzePage() {
  const [file, setFile] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const handleAnalyze = async () => {
    if (!file || !jobDescription.trim()) {
      setError('Please upload a resume and enter a job description.')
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
      const data = await analyzeResumeDirect(file, jobDescription)
      setResult(data)
    } catch (err) {
      const msg = err.response?.data?.detail || 'Analysis failed. Please try again.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Analyze Your Resume</h1>
      <p className="text-gray-600 mb-8">Upload your resume and paste the job description to get a detailed ATS analysis.</p>

      <div className="grid lg:grid-cols-2 gap-8">
        {/* Input Panel */}
        <div className="space-y-6">
          <div className="card">
            <label className="block text-sm font-semibold text-gray-700 mb-3">Resume</label>
            <FileUpload file={file} onFileChange={setFile} />
          </div>

          <div className="card">
            <label className="block text-sm font-semibold text-gray-700 mb-3">Job Description</label>
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              rows={10}
              placeholder="Paste the full job description here..."
              className="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
            />
          </div>

          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
              {error}
            </div>
          )}

          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="btn-primary w-full flex items-center justify-center gap-2"
          >
            {loading && <Loader2 className="w-4 h-4 animate-spin" />}
            {loading ? 'Analyzing...' : 'Analyze Resume'}
          </button>
        </div>

        {/* Results Panel */}
        <div>
          {result && (
            <div className="space-y-6">
              {/* Scores */}
              <div className="card">
                <h2 className="text-lg font-semibold text-gray-900 mb-6">Score Breakdown</h2>
                <div className="flex justify-center mb-6">
                  <ScoreRing score={result.final_score} label="Overall Score" size={140} />
                </div>
                <div className="grid grid-cols-3 gap-4">
                  <ScoreRing score={result.keyword_score} label="Keywords" size={90} />
                  <ScoreRing score={result.semantic_score} label="Relevance" size={90} />
                  <ScoreRing score={result.ats_score} label="ATS" size={90} />
                </div>
              </div>

              {/* Feedback */}
              <div className="card">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">Feedback</h2>
                <FeedbackList
                  suggestions={result.suggestions}
                  missingKeywords={result.missing_keywords}
                />
              </div>

              {/* Extracted Skills */}
              {result.extracted_data?.skills?.length > 0 && (
                <div className="card">
                  <h2 className="text-lg font-semibold text-gray-900 mb-3">Detected Skills</h2>
                  <div className="flex flex-wrap gap-2">
                    {result.extracted_data.skills.map((skill, i) => (
                      <span key={i} className="px-3 py-1 bg-green-50 text-green-700 border border-green-200 rounded-full text-xs font-medium">
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {!result && !loading && (
            <div className="card flex flex-col items-center justify-center h-full min-h-[400px] text-center">
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mb-4">
                <BarChart3 className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-gray-500 text-sm">Upload a resume and job description to see your analysis results here.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
