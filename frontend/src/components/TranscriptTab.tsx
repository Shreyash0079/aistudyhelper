import { useState, useMemo } from 'react'
import type { TranscriptSegment } from '../types'
import { TimestampLink, fmt } from './TimestampLink'

interface Props {
  segments: TranscriptSegment[]
  videoId: string
  onSeek?: (s: number) => void
  isDark: boolean
}

export function TranscriptTab({ segments, videoId, onSeek, isDark }: Props) {
  const [query, setQuery] = useState('')
  const border = isDark ? '#2d3150' : '#e8eaf0'
  const inputBg = isDark ? '#0f1117' : '#f8f9ff'

  const filtered = useMemo(() => {
    if (!query.trim()) return segments
    const q = query.toLowerCase()
    return segments.filter(s => s.text.toLowerCase().includes(q))
  }, [segments, query])

  return (
    <div>
      <input
        value={query}
        onChange={e => setQuery(e.target.value)}
        placeholder="🔍 Search transcript…"
        style={{
          width: '100%', padding: '10px 14px', borderRadius: 10, fontSize: 14,
          border: `1.5px solid ${border}`, background: inputBg,
          color: isDark ? '#e8eaf6' : '#1a1a2e', outline: 'none',
          boxSizing: 'border-box', marginBottom: 14,
        }}
      />
      {filtered.length === 0 && <p style={{ textAlign: 'center', opacity: 0.5 }}>No results for "{query}"</p>}
      <div style={{ maxHeight: 420, overflowY: 'auto' }}>
        {filtered.map(seg => (
          <div key={seg.id} style={{ display: 'flex', gap: 12, padding: '8px 0', borderBottom: `1px solid ${border}` }}>
            <div style={{ width: 55, flexShrink: 0, paddingTop: 2 }}>
              <TimestampLink videoId={videoId} start={seg.start} onSeek={onSeek} label={fmt(seg.start)} />
            </div>
            <span style={{ fontSize: 14, lineHeight: 1.6, opacity: 0.9 }}>{seg.text}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
