import { useState } from 'react'
import { FileDown, Eye, Palette } from 'lucide-react'
import ResumeForm from '../components/resume-builder/ResumeForm'
import ResumePreview from '../components/resume-builder/ResumePreview'
import TemplateSelector from '../components/resume-builder/TemplateSelector'

const EMPTY_RESUME = {
  personalInfo: { fullName: '', email: '', phone: '', location: '', linkedin: '', website: '' },
  summary: '',
  experience: [{ id: 1, title: '', company: '', location: '', startDate: '', endDate: '', current: false, bullets: [''] }],
  education: [{ id: 1, degree: '', school: '', location: '', graduationDate: '', gpa: '' }],
  skills: [''],
  projects: [{ id: 1, name: '', description: '', technologies: '', link: '' }],
  certifications: [''],
}

export default function BuilderPage() {
  const [resumeData, setResumeData] = useState(EMPTY_RESUME)
  const [template, setTemplate] = useState('professional')
  const [showPreview, setShowPreview] = useState(false)

  const handleExportPDF = () => {
    // Open print dialog for PDF export
    const previewWindow = window.open('', '_blank')
    const html = generateHTML(resumeData, template)
    previewWindow.document.write(html)
    previewWindow.document.close()
    setTimeout(() => previewWindow.print(), 500)
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Resume Builder</h1>
          <p className="text-gray-600 text-sm">Choose a template, fill in your details, and export as PDF.</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowPreview(!showPreview)}
            className="btn-secondary flex items-center gap-2 text-sm"
          >
            <Eye className="w-4 h-4" />
            {showPreview ? 'Edit' : 'Preview'}
          </button>
          <button onClick={handleExportPDF} className="btn-primary flex items-center gap-2 text-sm">
            <FileDown className="w-4 h-4" />
            Export PDF
          </button>
        </div>
      </div>

      {/* Template Selector */}
      <TemplateSelector selected={template} onSelect={setTemplate} />

      {/* Main Content */}
      <div className="mt-8 grid lg:grid-cols-2 gap-8">
        {/* Form */}
        <div className={showPreview ? 'hidden lg:block' : ''}>
          <ResumeForm data={resumeData} onChange={setResumeData} />
        </div>

        {/* Preview */}
        <div className={!showPreview ? 'hidden lg:block' : ''}>
          <div className="sticky top-20">
            <div className="card p-0 overflow-hidden">
              <div className="bg-gray-100 px-4 py-2 border-b flex items-center gap-2">
                <Eye className="w-4 h-4 text-gray-500" />
                <span className="text-xs font-medium text-gray-600">Live Preview</span>
              </div>
              <div className="p-6 bg-white min-h-[800px] overflow-auto" style={{ maxHeight: '85vh' }}>
                <ResumePreview data={resumeData} template={template} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

// Generate printable HTML for PDF export
function generateHTML(data, template) {
  const colors = {
    professional: { primary: '#1e40af', bg: '#fff' },
    modern: { primary: '#059669', bg: '#fff' },
    minimal: { primary: '#374151', bg: '#fff' },
    creative: { primary: '#7c3aed', bg: '#fff' },
    executive: { primary: '#0f172a', bg: '#fff' },
    tech: { primary: '#0891b2', bg: '#fff' },
    startup: { primary: '#e11d48', bg: '#fff' },
    elegant: { primary: '#78350f', bg: '#fff' },
    compact: { primary: '#4338ca', bg: '#fff' },
    impact: { primary: '#ea580c', bg: '#fff' },
  }
  const c = colors[template] || colors.professional

  return `<!DOCTYPE html><html><head><meta charset="utf-8"/>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 11pt; color: #1f2937; line-height: 1.5; padding: 40px 50px; }
  h1 { font-size: 22pt; color: ${c.primary}; margin-bottom: 4px; }
  h2 { font-size: 11pt; color: ${c.primary}; text-transform: uppercase; letter-spacing: 1px; border-bottom: 1.5px solid ${c.primary}; padding-bottom: 3px; margin: 16px 0 8px; }
  h3 { font-size: 11pt; font-weight: 600; }
  .contact { font-size: 9pt; color: #4b5563; margin-bottom: 12px; }
  .contact span { margin-right: 12px; }
  .summary { margin-bottom: 8px; font-size: 10pt; color: #374151; }
  .entry { margin-bottom: 10px; }
  .entry-header { display: flex; justify-content: space-between; align-items: baseline; }
  .entry-header .right { font-size: 9pt; color: #6b7280; }
  .entry-sub { font-size: 9.5pt; color: #4b5563; }
  ul { padding-left: 18px; margin-top: 4px; }
  li { margin-bottom: 2px; font-size: 10pt; }
  .skills { display: flex; flex-wrap: wrap; gap: 6px; }
  .skill-tag { background: ${c.primary}11; color: ${c.primary}; padding: 2px 10px; border-radius: 3px; font-size: 9pt; }
  @media print { body { padding: 30px 40px; } }
</style></head><body>
<h1>${data.personalInfo.fullName || 'Your Name'}</h1>
<div class="contact">
  ${data.personalInfo.email ? `<span>${data.personalInfo.email}</span>` : ''}
  ${data.personalInfo.phone ? `<span>${data.personalInfo.phone}</span>` : ''}
  ${data.personalInfo.location ? `<span>${data.personalInfo.location}</span>` : ''}
  ${data.personalInfo.linkedin ? `<span>${data.personalInfo.linkedin}</span>` : ''}
</div>
${data.summary ? `<p class="summary">${data.summary}</p>` : ''}
${data.experience.some(e => e.title) ? `<h2>Experience</h2>${data.experience.filter(e => e.title).map(e => `
<div class="entry">
  <div class="entry-header"><h3>${e.title} — ${e.company}</h3><span class="right">${e.startDate}${e.endDate ? ' – ' + e.endDate : e.current ? ' – Present' : ''}</span></div>
  <div class="entry-sub">${e.location || ''}</div>
  ${e.bullets.filter(b => b).length ? `<ul>${e.bullets.filter(b => b).map(b => `<li>${b}</li>`).join('')}</ul>` : ''}
</div>`).join('')}` : ''}
${data.education.some(e => e.degree) ? `<h2>Education</h2>${data.education.filter(e => e.degree).map(e => `
<div class="entry">
  <div class="entry-header"><h3>${e.degree}</h3><span class="right">${e.graduationDate || ''}</span></div>
  <div class="entry-sub">${e.school}${e.location ? ', ' + e.location : ''}${e.gpa ? ' • GPA: ' + e.gpa : ''}</div>
</div>`).join('')}` : ''}
${data.skills.filter(s => s).length ? `<h2>Skills</h2><div class="skills">${data.skills.filter(s => s).map(s => `<span class="skill-tag">${s}</span>`).join('')}</div>` : ''}
${data.projects.some(p => p.name) ? `<h2>Projects</h2>${data.projects.filter(p => p.name).map(p => `
<div class="entry">
  <h3>${p.name}${p.link ? ` <span style="font-weight:normal;font-size:9pt;color:#6b7280">— ${p.link}</span>` : ''}</h3>
  <div class="entry-sub">${p.description || ''}${p.technologies ? ' • Tech: ' + p.technologies : ''}</div>
</div>`).join('')}` : ''}
</body></html>`
}
