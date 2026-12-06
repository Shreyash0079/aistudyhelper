import { useState } from 'react'

interface Props {
  onSubmit: (url: string) => void
  loading: boolean
  isDark: boolean
  compact?: boolean
}

export function URLInput({ onSubmit, loading, compact }: Props) {
  const [url, setUrl] = useState('')
  const submit = () => { if (url.trim()) { onSubmit(url.trim()); setUrl('') } }

  return (
    <div style={{ display: 'flex', gap: 10 }}>
      <input
        value={url}
        onChange={e => setUrl(e.target.value)}
        onKeyDown={e => e.key === 'Enter' && submit()}
        disabled={loading}
        placeholder={compact ? '🔗 Process another video…' : '🔗 https://www.youtube.com/watch?v=...'}
        style={{
          flex: 1,
          padding: compact ? '10px 16px' : '14px 18px',
          borderRadius: 12,
          border: '1.5px solid rgba(0,212,255,0.3)',
          background: 'rgba(255,255,255,0.05)',
          color: '#e8f4ff',
          fontSize: compact ? 14 : 15,
          outline: 'none',
          backdropFilter: 'blur(10px)',
          transition: 'all 0.2s',
        }}
      />
      <button
        onClick={submit}
        disabled={loading || !url.trim()}
        className="btn-3d"
        style={{
          padding: compact ? '10px 20px' : '14px 26px',
          borderRadius: 12,
          border: 'none',
          background: loading || !url.trim()
            ? 'rgba(255,255,255,0.1)'
            : 'linear-gradient(135deg,#667eea,#00d4ff)',
          color: loading || !url.trim() ? 'rgba(255,255,255,0.4)' : '#fff',
          fontWeight: 800,
          fontSize: compact ? 13 : 15,
          cursor: loading || !url.trim() ? 'not-allowed' : 'pointer',
          whiteSpace: 'nowrap',
          letterSpacing: 0.5,
          boxShadow: loading || !url.trim()
            ? 'none'
            : '0 4px 20px rgba(0,212,255,0.4), 0 2px 8px rgba(102,126,234,0.3)',
          transition: 'all 0.2s',
        }}
      >
        {loading ? '⏳ Working…' : '🚀 Process'}
      </button>
    </div>
  )
}
