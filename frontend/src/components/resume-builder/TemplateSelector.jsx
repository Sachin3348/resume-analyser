import { Briefcase, GraduationCap, Sparkles, Code, Layers, Crown, Rocket, Palette, LayoutGrid, Zap } from 'lucide-react'

const TEMPLATES = [
  { id: 'professional', name: 'Professional', desc: 'Corporate & classic', color: '#1e40af', icon: Briefcase },
  { id: 'modern', name: 'Modern', desc: 'Clean & bold', color: '#059669', icon: Sparkles },
  { id: 'minimal', name: 'Minimal', desc: 'Simple elegance', color: '#374151', icon: Layers },
  { id: 'creative', name: 'Creative', desc: 'Stand out', color: '#7c3aed', icon: Palette },
  { id: 'executive', name: 'Executive', desc: 'Senior leadership', color: '#0f172a', icon: Crown },
  { id: 'tech', name: 'Tech', desc: 'Developer focused', color: '#0891b2', icon: Code },
  { id: 'startup', name: 'Startup', desc: 'Modern & dynamic', color: '#e11d48', icon: Rocket },
  { id: 'elegant', name: 'Elegant', desc: 'Sophisticated', color: '#78350f', icon: GraduationCap },
  { id: 'compact', name: 'Compact', desc: 'Dense & detailed', color: '#4338ca', icon: LayoutGrid },
  { id: 'impact', name: 'Impact', desc: 'Bold statements', color: '#ea580c', icon: Zap },
]

export default function TemplateSelector({ selected, onSelect }) {
  return (
    <div>
      <div className="flex items-center gap-2 mb-3">
        <Palette className="w-4 h-4 text-gray-500" />
        <span className="text-sm font-semibold text-gray-700">Choose Template</span>
        <span className="text-xs text-gray-400">({TEMPLATES.length} options)</span>
      </div>
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3">
        {TEMPLATES.map(({ id, name, desc, color, icon: Icon }) => (
          <button
            key={id}
            onClick={() => onSelect(id)}
            className={`group relative p-3 rounded-xl border-2 text-left transition-all ${
              selected === id
                ? 'shadow-md scale-[1.02]'
                : 'border-gray-200 hover:border-gray-300 bg-white hover:shadow-sm'
            }`}
            style={selected === id ? { borderColor: color, backgroundColor: `${color}08` } : {}}
          >
            {/* Color bar */}
            <div
              className="w-full h-1.5 rounded-full mb-2.5 opacity-80"
              style={{ backgroundColor: color }}
            />
            <Icon className="w-4 h-4 mb-1.5" style={{ color }} />
            <p className="font-semibold text-xs text-gray-900">{name}</p>
            <p className="text-[10px] text-gray-500">{desc}</p>
            {selected === id && (
              <div
                className="absolute top-2 right-2 w-2 h-2 rounded-full"
                style={{ backgroundColor: color }}
              />
            )}
          </button>
        ))}
      </div>
    </div>
  )
}

export { TEMPLATES }

