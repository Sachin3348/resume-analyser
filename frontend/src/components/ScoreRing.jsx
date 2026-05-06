import { buildStyles, CircularProgressbar } from 'react-circular-progressbar'
import 'react-circular-progressbar/dist/styles.css'

function getColor(score) {
  if (score >= 75) return '#16a34a'
  if (score >= 50) return '#f59e0b'
  return '#ef4444'
}

export default function ScoreRing({ score, label, size = 120 }) {
  const color = getColor(score)

  return (
    <div className="flex flex-col items-center gap-2">
      <div style={{ width: size, height: size }}>
        <CircularProgressbar
          value={score}
          text={`${Math.round(score)}`}
          styles={buildStyles({
            textSize: '28px',
            textColor: color,
            pathColor: color,
            trailColor: '#f3f4f6',
          })}
        />
      </div>
      <span className="text-sm font-medium text-gray-600">{label}</span>
    </div>
  )
}
