interface Props {
  videoId: string
  start: number
  onSeek?: (s: number) => void
  label?: string
}

export function fmt(seconds: number) {
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  return `${m}:${String(s).padStart(2,'0')}`
}

export function TimestampLink({ videoId, start, onSeek, label }: Props) {
  const display = label ?? `▶ ${fmt(start)}`
  if (onSeek) {
    return (
      <button onClick={() => onSeek(start)} style={{
        background: 'none', border: 'none', color: '#667eea',
        cursor: 'pointer', padding: 0, textDecoration: 'underline',
        fontSize: 'inherit', fontWeight: 600,
      }}>{display}</button>
    )
  }
  return (
    <a href={`https://www.youtube.com/watch?v=${videoId}&t=${Math.floor(start)}s`}
      target="_blank" rel="noopener noreferrer"
      style={{ color: '#667eea', fontWeight: 600, textDecoration: 'none' }}>
      {display}
    </a>
  )
}
