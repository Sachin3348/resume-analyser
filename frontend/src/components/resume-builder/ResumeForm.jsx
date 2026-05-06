import { Plus, Trash2 } from 'lucide-react'

export default function ResumeForm({ data, onChange }) {
  const update = (section, value) => onChange({ ...data, [section]: value })

  const updatePersonal = (field, value) =>
    update('personalInfo', { ...data.personalInfo, [field]: value })

  return (
    <div className="space-y-6">
      {/* Personal Info */}
      <Section title="Personal Information">
        <div className="grid grid-cols-2 gap-3">
          <Input label="Full Name" value={data.personalInfo.fullName} onChange={v => updatePersonal('fullName', v)} full />
          <Input label="Email" value={data.personalInfo.email} onChange={v => updatePersonal('email', v)} />
          <Input label="Phone" value={data.personalInfo.phone} onChange={v => updatePersonal('phone', v)} />
          <Input label="Location" value={data.personalInfo.location} onChange={v => updatePersonal('location', v)} />
          <Input label="LinkedIn URL" value={data.personalInfo.linkedin} onChange={v => updatePersonal('linkedin', v)} />
          <Input label="Website" value={data.personalInfo.website} onChange={v => updatePersonal('website', v)} />
        </div>
      </Section>

      {/* Summary */}
      <Section title="Professional Summary">
        <textarea
          value={data.summary}
          onChange={e => update('summary', e.target.value)}
          rows={3}
          placeholder="Experienced software engineer with 5+ years..."
          className="input-field"
        />
      </Section>

      {/* Experience */}
      <Section title="Experience">
        {data.experience.map((exp, idx) => (
          <div key={exp.id} className="p-4 border border-gray-200 rounded-lg mb-4 relative">
            {data.experience.length > 1 && (
              <button
                onClick={() => update('experience', data.experience.filter((_, i) => i !== idx))}
                className="absolute top-3 right-3 text-gray-400 hover:text-red-500"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            )}
            <div className="grid grid-cols-2 gap-3 mb-3">
              <Input label="Job Title" value={exp.title} onChange={v => updateExp(idx, 'title', v)} />
              <Input label="Company" value={exp.company} onChange={v => updateExp(idx, 'company', v)} />
              <Input label="Location" value={exp.location} onChange={v => updateExp(idx, 'location', v)} />
              <Input label="Start Date" value={exp.startDate} onChange={v => updateExp(idx, 'startDate', v)} placeholder="Jan 2022" />
              <Input label="End Date" value={exp.endDate} onChange={v => updateExp(idx, 'endDate', v)} placeholder="Present" />
            </div>
            <label className="text-xs font-medium text-gray-600 mb-1 block">Bullet Points</label>
            {exp.bullets.map((b, bi) => (
              <div key={bi} className="flex items-center gap-2 mb-2">
                <span className="text-gray-400 text-xs">•</span>
                <input
                  value={b}
                  onChange={e => {
                    const newBullets = [...exp.bullets]
                    newBullets[bi] = e.target.value
                    updateExp(idx, 'bullets', newBullets)
                  }}
                  placeholder="Achieved X by doing Y, resulting in Z"
                  className="input-field text-sm flex-1"
                />
                {exp.bullets.length > 1 && (
                  <button
                    onClick={() => updateExp(idx, 'bullets', exp.bullets.filter((_, i) => i !== bi))}
                    className="text-gray-400 hover:text-red-500"
                  >
                    <Trash2 className="w-3 h-3" />
                  </button>
                )}
              </div>
            ))}
            <button
              onClick={() => updateExp(idx, 'bullets', [...exp.bullets, ''])}
              className="text-xs text-primary-600 hover:text-primary-700 font-medium"
            >
              + Add bullet
            </button>
          </div>
        ))}
        <AddButton onClick={() => update('experience', [...data.experience, { id: Date.now(), title: '', company: '', location: '', startDate: '', endDate: '', current: false, bullets: [''] }])} label="Add Experience" />
      </Section>

      {/* Education */}
      <Section title="Education">
        {data.education.map((edu, idx) => (
          <div key={edu.id} className="p-4 border border-gray-200 rounded-lg mb-4 relative">
            {data.education.length > 1 && (
              <button
                onClick={() => update('education', data.education.filter((_, i) => i !== idx))}
                className="absolute top-3 right-3 text-gray-400 hover:text-red-500"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            )}
            <div className="grid grid-cols-2 gap-3">
              <Input label="Degree" value={edu.degree} onChange={v => updateEdu(idx, 'degree', v)} placeholder="B.S. Computer Science" />
              <Input label="School" value={edu.school} onChange={v => updateEdu(idx, 'school', v)} />
              <Input label="Location" value={edu.location} onChange={v => updateEdu(idx, 'location', v)} />
              <Input label="Graduation Date" value={edu.graduationDate} onChange={v => updateEdu(idx, 'graduationDate', v)} placeholder="May 2020" />
              <Input label="GPA (optional)" value={edu.gpa} onChange={v => updateEdu(idx, 'gpa', v)} />
            </div>
          </div>
        ))}
        <AddButton onClick={() => update('education', [...data.education, { id: Date.now(), degree: '', school: '', location: '', graduationDate: '', gpa: '' }])} label="Add Education" />
      </Section>

      {/* Skills */}
      <Section title="Skills">
        <div className="flex flex-wrap gap-2 mb-3">
          {data.skills.map((skill, idx) => (
            <div key={idx} className="flex items-center gap-1">
              <input
                value={skill}
                onChange={e => {
                  const newSkills = [...data.skills]
                  newSkills[idx] = e.target.value
                  update('skills', newSkills)
                }}
                placeholder="e.g. React"
                className="input-field text-sm w-32"
              />
              {data.skills.length > 1 && (
                <button onClick={() => update('skills', data.skills.filter((_, i) => i !== idx))} className="text-gray-400 hover:text-red-500">
                  <Trash2 className="w-3 h-3" />
                </button>
              )}
            </div>
          ))}
        </div>
        <button onClick={() => update('skills', [...data.skills, ''])} className="text-xs text-primary-600 hover:text-primary-700 font-medium">
          + Add Skill
        </button>
      </Section>

      {/* Projects */}
      <Section title="Projects">
        {data.projects.map((proj, idx) => (
          <div key={proj.id} className="p-4 border border-gray-200 rounded-lg mb-4 relative">
            {data.projects.length > 1 && (
              <button
                onClick={() => update('projects', data.projects.filter((_, i) => i !== idx))}
                className="absolute top-3 right-3 text-gray-400 hover:text-red-500"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            )}
            <div className="grid grid-cols-2 gap-3">
              <Input label="Project Name" value={proj.name} onChange={v => updateProj(idx, 'name', v)} />
              <Input label="Link" value={proj.link} onChange={v => updateProj(idx, 'link', v)} placeholder="github.com/..." />
              <Input label="Technologies" value={proj.technologies} onChange={v => updateProj(idx, 'technologies', v)} placeholder="React, Node.js, PostgreSQL" full />
            </div>
            <div className="mt-3">
              <Input label="Description" value={proj.description} onChange={v => updateProj(idx, 'description', v)} placeholder="Built a full-stack app that..." full />
            </div>
          </div>
        ))}
        <AddButton onClick={() => update('projects', [...data.projects, { id: Date.now(), name: '', description: '', technologies: '', link: '' }])} label="Add Project" />
      </Section>
    </div>
  )

  function updateExp(idx, field, value) {
    const updated = [...data.experience]
    updated[idx] = { ...updated[idx], [field]: value }
    update('experience', updated)
  }

  function updateEdu(idx, field, value) {
    const updated = [...data.education]
    updated[idx] = { ...updated[idx], [field]: value }
    update('education', updated)
  }

  function updateProj(idx, field, value) {
    const updated = [...data.projects]
    updated[idx] = { ...updated[idx], [field]: value }
    update('projects', updated)
  }
}

// --- Shared sub-components ---

function Section({ title, children }) {
  return (
    <div className="card">
      <h2 className="text-sm font-semibold text-gray-900 mb-4">{title}</h2>
      {children}
    </div>
  )
}

function Input({ label, value, onChange, placeholder = '', full = false }) {
  return (
    <div className={full ? 'col-span-2' : ''}>
      <label className="text-xs font-medium text-gray-600 mb-1 block">{label}</label>
      <input
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder={placeholder}
        className="input-field"
      />
    </div>
  )
}

function AddButton({ onClick, label }) {
  return (
    <button onClick={onClick} className="flex items-center gap-1 text-sm text-primary-600 hover:text-primary-700 font-medium">
      <Plus className="w-4 h-4" /> {label}
    </button>
  )
}
