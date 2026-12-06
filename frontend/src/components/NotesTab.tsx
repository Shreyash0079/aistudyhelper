import { useState, useEffect } from 'react'

interface Props { videoId: string; isDark: boolean }

export function NotesTab({ videoId, isDark }: Props) {
  const key = `edutube_notes_${videoId}`
  const [notes, setNotes] = useState(() => localStorage.getItem(key) ?? '')
  const [saved,  setSaved] = useState(false)

  useEffect(() => { setNotes(localStorage.getItem(key) ?? '') }, [key])

  const save = (val: string) => {
    setNotes(val)
    localStorage.setItem(key, val)
    setSaved(true)
    setTimeout(() => setSaved(false), 1500)
  }

  const border  = isDark ? '#3d4175' : '#d0d5e8'
  const inputBg = isDark ? '#0f1117' : '#f8f9ff'

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
        <span style={{ fontSize: 13, opacity: 0.6 }}>✏️ Your notes — saved locally in browser</span>
        {saved && <span style={{ fontSize: 13, color: '#43a047', fontWeight: 600 }}>✅ Saved</span>}
      </div>
      <textarea
        value={notes}
        onChange={e => save(e.target.value)}
        placeholder="Write your personal study notes here…"
        style={{
          width: '100%', minHeight: 320, padding: '14px 16px', borderRadius: 10,
          border: `1.5px solid ${border}`, background: inputBg,
          color: isDark ? '#e8eaf6' : '#1a1a2e',
          fontSize: 14, lineHeight: 1.7, resize: 'vertical', outline: 'none',
          boxSizing: 'border-box', fontFamily: 'inherit',
        }}
      />
    </div>
  )
}
