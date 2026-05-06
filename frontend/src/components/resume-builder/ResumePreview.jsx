const TEMPLATE_STYLES = {
  professional: { heading: 'text-blue-800', border: 'border-blue-800', accent: 'bg-blue-50 text-blue-700', layout: 'single', headerBg: '', nameSz: 'text-2xl' },
  modern: { heading: 'text-emerald-700', border: 'border-emerald-600', accent: 'bg-emerald-50 text-emerald-700', layout: 'single', headerBg: 'bg-emerald-600 text-white p-5 rounded-lg mb-4', nameSz: 'text-xl' },
  minimal: { heading: 'text-gray-800', border: 'border-gray-300', accent: 'bg-gray-100 text-gray-700', layout: 'single', headerBg: '', nameSz: 'text-2xl' },
  creative: { heading: 'text-violet-700', border: 'border-violet-400', accent: 'bg-violet-50 text-violet-700', layout: 'sidebar', sidebarBg: 'bg-violet-700', nameSz: 'text-xl' },
  executive: { heading: 'text-slate-900', border: 'border-slate-900', accent: 'bg-slate-100 text-slate-800', layout: 'single', headerBg: 'bg-slate-900 text-white p-6 rounded-none mb-4 -m-6 mb-4', nameSz: 'text-2xl' },
  tech: { heading: 'text-cyan-700', border: 'border-cyan-500', accent: 'bg-cyan-50 text-cyan-700 font-mono', layout: 'sidebar', sidebarBg: 'bg-cyan-800', nameSz: 'text-lg' },
  startup: { heading: 'text-rose-600', border: 'border-rose-400', accent: 'bg-rose-50 text-rose-700', layout: 'single', headerBg: '', nameSz: 'text-3xl' },
  elegant: { heading: 'text-amber-900', border: 'border-amber-800', accent: 'bg-amber-50 text-amber-800', layout: 'single', headerBg: 'border-b-4 border-amber-800 pb-4 mb-4', nameSz: 'text-2xl' },
  compact: { heading: 'text-indigo-700', border: 'border-indigo-400', accent: 'bg-indigo-50 text-indigo-700', layout: 'two-col', nameSz: 'text-lg' },
  impact: { heading: 'text-orange-600', border: 'border-orange-500', accent: 'bg-orange-50 text-orange-700', layout: 'single', headerBg: 'bg-gradient-to-r from-orange-500 to-amber-500 text-white p-5 rounded-xl mb-4', nameSz: 'text-2xl' },
}

export default function ResumePreview({ data, template }) {
  const style = TEMPLATE_STYLES[template] || TEMPLATE_STYLES.professional

  if (style.layout === 'sidebar') return <SidebarLayout data={data} style={style} />
  if (style.layout === 'two-col') return <TwoColLayout data={data} style={style} />
  return <SingleColLayout data={data} style={style} />
}

// ---------------------------------------------------------------------------
// Single Column Layout (Professional, Modern, Minimal, Executive, Startup, Elegant, Impact)
// ---------------------------------------------------------------------------
function SingleColLayout({ data, style }) {
  return (
    <div className="text-[11px] leading-relaxed">
      {/* Header */}
      <div className={style.headerBg || ''}>
        <h1 className={`${style.nameSz} font-bold ${style.headerBg ? '' : style.heading}`}>
          {data.personalInfo.fullName || 'Your Name'}
        </h1>
        <ContactLine data={data} light={!!style.headerBg} />
      </div>

      {data.summary && <p className="text-[10px] text-gray-600 mb-4">{data.summary}</p>}

      <ExperienceSection data={data} style={style} />
      <EducationSection data={data} style={style} />
      <SkillsSection data={data} style={style} />
      <ProjectsSection data={data} style={style} />
    </div>
  )
}

// ---------------------------------------------------------------------------
// Sidebar Layout (Creative, Tech)
// ---------------------------------------------------------------------------
function SidebarLayout({ data, style }) {
  return (
    <div className="flex text-[11px] leading-relaxed -m-6">
      {/* Sidebar */}
      <div className={`w-[35%] ${style.sidebarBg} text-white p-5 min-h-[800px]`}>
        <h1 className={`${style.nameSz} font-bold mb-1`}>
          {data.personalInfo.fullName || 'Your Name'}
        </h1>
        <div className="text-[9px] opacity-80 space-y-0.5 mb-5">
          {data.personalInfo.email && <div>{data.personalInfo.email}</div>}
          {data.personalInfo.phone && <div>{data.personalInfo.phone}</div>}
          {data.personalInfo.location && <div>{data.personalInfo.location}</div>}
          {data.personalInfo.linkedin && <div>{data.personalInfo.linkedin}</div>}
          {data.personalInfo.website && <div>{data.personalInfo.website}</div>}
        </div>

        {/* Skills in sidebar */}
        {data.skills.filter(s => s).length > 0 && (
          <>
            <h2 className="text-[9px] uppercase tracking-widest font-bold border-b border-white/30 pb-1 mb-2">Skills</h2>
            <div className="flex flex-wrap gap-1.5 mb-5">
              {data.skills.filter(s => s).map((s, i) => (
                <span key={i} className="px-2 py-0.5 rounded bg-white/15 text-[9px]">{s}</span>
              ))}
            </div>
          </>
        )}

        {/* Education in sidebar */}
        {data.education.some(e => e.degree) && (
          <>
            <h2 className="text-[9px] uppercase tracking-widest font-bold border-b border-white/30 pb-1 mb-2">Education</h2>
            {data.education.filter(e => e.degree).map((edu, i) => (
              <div key={i} className="mb-2">
                <div className="font-semibold text-[10px]">{edu.degree}</div>
                <div className="text-[9px] opacity-80">{edu.school}</div>
                <div className="text-[8px] opacity-60">{edu.graduationDate}</div>
              </div>
            ))}
          </>
        )}
      </div>

      {/* Main content */}
      <div className="flex-1 p-5">
        {data.summary && <p className="text-[10px] text-gray-600 mb-4">{data.summary}</p>}
        <ExperienceSection data={data} style={style} />
        <ProjectsSection data={data} style={style} />
      </div>
    </div>
  )
}

// ---------------------------------------------------------------------------
// Two-Column Layout (Compact)
// ---------------------------------------------------------------------------
function TwoColLayout({ data, style }) {
  return (
    <div className="text-[10px] leading-relaxed">
      <div className="text-center mb-3">
        <h1 className={`${style.nameSz} font-bold ${style.heading}`}>
          {data.personalInfo.fullName || 'Your Name'}
        </h1>
        <ContactLine data={data} center />
      </div>

      {data.summary && <p className="text-[9px] text-gray-600 mb-3 text-center">{data.summary}</p>}

      <div className="grid grid-cols-2 gap-4">
        <div>
          <ExperienceSection data={data} style={style} />
          <ProjectsSection data={data} style={style} />
        </div>
        <div>
          <EducationSection data={data} style={style} />
          <SkillsSection data={data} style={style} />
        </div>
      </div>
    </div>
  )
}

// ---------------------------------------------------------------------------
// Shared section components
// ---------------------------------------------------------------------------
function ContactLine({ data, light = false, center = false }) {
  const items = [data.personalInfo.email, data.personalInfo.phone, data.personalInfo.location, data.personalInfo.linkedin, data.personalInfo.website].filter(Boolean)
  if (!items.length) return null
  return (
    <div className={`flex flex-wrap gap-x-3 text-[9px] mt-1 ${center ? 'justify-center' : ''} ${light ? 'opacity-80' : 'text-gray-500'}`}>
      {items.map((item, i) => <span key={i}>{item}</span>)}
    </div>
  )
}

function SectionHeader({ title, style }) {
  return (
    <h2 className={`text-[10px] uppercase tracking-widest font-bold ${style.heading} border-b ${style.border} pb-0.5 mt-4 mb-2`}>
      {title}
    </h2>
  )
}

function ExperienceSection({ data, style }) {
  if (!data.experience.some(e => e.title)) return null
  return (
    <>
      <SectionHeader title="Experience" style={style} />
      {data.experience.filter(e => e.title).map((exp, i) => (
        <div key={i} className="mb-3">
          <div className="flex justify-between items-baseline">
            <span className="font-semibold text-[11px]">{exp.title} — {exp.company}</span>
            <span className="text-[9px] text-gray-500">{exp.startDate}{exp.endDate ? ` – ${exp.endDate}` : exp.current ? ' – Present' : ''}</span>
          </div>
          {exp.location && <div className="text-[9px] text-gray-500">{exp.location}</div>}
          {exp.bullets.filter(b => b).length > 0 && (
            <ul className="list-disc pl-4 mt-1 space-y-0.5">
              {exp.bullets.filter(b => b).map((b, bi) => (
                <li key={bi} className="text-[10px]">{b}</li>
              ))}
            </ul>
          )}
        </div>
      ))}
    </>
  )
}

function EducationSection({ data, style }) {
  if (!data.education.some(e => e.degree)) return null
  return (
    <>
      <SectionHeader title="Education" style={style} />
      {data.education.filter(e => e.degree).map((edu, i) => (
        <div key={i} className="mb-2">
          <div className="flex justify-between items-baseline">
            <span className="font-semibold text-[11px]">{edu.degree}</span>
            <span className="text-[9px] text-gray-500">{edu.graduationDate}</span>
          </div>
          <div className="text-[9px] text-gray-500">
            {edu.school}{edu.location ? `, ${edu.location}` : ''}{edu.gpa ? ` • GPA: ${edu.gpa}` : ''}
          </div>
        </div>
      ))}
    </>
  )
}

function SkillsSection({ data, style }) {
  if (!data.skills.filter(s => s).length) return null
  return (
    <>
      <SectionHeader title="Skills" style={style} />
      <div className="flex flex-wrap gap-1.5">
        {data.skills.filter(s => s).map((s, i) => (
          <span key={i} className={`px-2 py-0.5 rounded text-[9px] font-medium ${style.accent}`}>{s}</span>
        ))}
      </div>
    </>
  )
}

function ProjectsSection({ data, style }) {
  if (!data.projects.some(p => p.name)) return null
  return (
    <>
      <SectionHeader title="Projects" style={style} />
      {data.projects.filter(p => p.name).map((p, i) => (
        <div key={i} className="mb-2">
          <span className="font-semibold text-[11px]">{p.name}</span>
          {p.link && <span className="text-[9px] text-gray-500 ml-2">{p.link}</span>}
          {p.description && <div className="text-[10px] text-gray-600">{p.description}</div>}
          {p.technologies && <div className="text-[9px] text-gray-500 mt-0.5">Tech: {p.technologies}</div>}
        </div>
      ))}
    </>
  )
}
