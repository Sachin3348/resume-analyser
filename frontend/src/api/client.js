import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

// Phase 1: Direct analysis
export async function analyzeResumeDirect(file, jobDescription) {
  const formData = new FormData()
  formData.append('resume', file)
  formData.append('job_description', jobDescription)
  const res = await api.post('/v1/analyze-resume', formData)
  return res.data
}

// Phase 2: Upload resume
export async function uploadResume(file, userId = null) {
  const formData = new FormData()
  formData.append('resume', file)
  if (userId) formData.append('user_id', userId)
  const res = await api.post('/v2/resumes', formData)
  return res.data
}

// Phase 2: Trigger analysis
export async function triggerAnalysis(resumeId, jobDescription) {
  const res = await api.post('/v2/analysis', {
    resume_id: resumeId,
    job_description: jobDescription,
  })
  return res.data
}

// Phase 2: Get analysis result
export async function getAnalysis(analysisId) {
  const res = await api.get(`/v2/analysis/${analysisId}`)
  return res.data
}

// Phase 2: Get resume insights
export async function getResumeInsights(resumeId) {
  const res = await api.get(`/v2/resumes/${resumeId}/insights`)
  return res.data
}

// Phase 2: Rewrite bullet
export async function rewriteBullet(bullet, jobDescription) {
  const res = await api.post('/v2/rewrite-bullet', {
    bullet,
    job_description: jobDescription,
  })
  return res.data
}
