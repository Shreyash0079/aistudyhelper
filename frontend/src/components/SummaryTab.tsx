import { useState, useEffect } from 'react'
import type { Language, SummaryResponse } from '../types'
import { getSummary } from '../api/client'
import { useTTS } from '../hooks/useTTS'

interface Props { videoId: string; language: Language; isDark: boolean }

export function SummaryTab({ videoId, language, isDark }: Props) {
  const [data, setData]       = useState<SummaryResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState<string | null>(null)
  const tts = useTTS(language)

  // Auto-clear when video or language changes
  useEffect(() => { setData(null); setError(null) }, [videoId, language])

  const generate = async () => {
    setLoading(true); setError(null)
    try { setData(await getSummary(videoId, language)) }
    catch (e: unknown) { setError(e instanceof Error ? e.message : 'Failed') }
    finally { setLoading(false) }
  }

  const card  = isDark ? '#252842' : '#f8f9ff'
  const border= isDark ? '#3d4175' : '#e0e4f5'

  return (
    <div>
      <div style={{ display: 'flex', gap: 10, marginBottom: 18, flexWrap: 'wrap', alignItems: 'center' }}>
        <button onClick={generate} disabled={loading} style={{
          padding: '10px 22px', borderRadius: 10, border: 'none',
          background: loading ? '#888' : 'linear-gradient(135deg,#667eea,#764ba2)',
          color: '#fff', fontWeight: 700, cursor: loading ? 'not-allowed' : 'pointer',
          boxShadow: loading ? 'none' : '0 2px 8px rgba(102,126,234,0.35)',
        }}>
          {loading ? '⏳ Generating…' : '✨ Generate Summary'}
        </button>
        {data && (
          <>
            <button onClick={() => tts.speak(data.summary)} disabled={tts.speaking} style={ttsBtn('#43a047')}>
              🔊 Listen
            </button>
            {tts.speaking && <button onClick={tts.stop} style={ttsBtn('#e53935')}>⏹ Stop</button>}
          </>
        )}
      </div>

      {tts.error && <div style={{ color: '#e53935', fontSize: 13, marginBottom: 10 }}>⚠️ {tts.error}</div>}
      {error && <div style={{ background: '#fce8e6', color: '#c62828', padding: '12px 16px', borderRadius: 10, marginBottom: 14, fontWeight: 500 }}>⚠️ {error}</div>}

      {data && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <Section title="📝 Summary" card={card} border={border}>
            <p style={{ lineHeight: 1.8, margin: 0 }}>{data.summary}</p>
          </Section>

          {data.key_concepts.length > 0 && (
            <Section title="🔑 Key Concepts" card={card} border={border}>
              <ul style={{ margin: 0, paddingLeft: 20 }}>
                {data.key_concepts.map((c, i) => (
                  <li key={i} style={{ marginBottom: 6, lineHeight: 1.6 }}>{c}</li>
                ))}
              </ul>
            </Section>
          )}

          {data.revision_notes && (
            <Section title="📌 Revision Notes" card={card} border={border}>
              <pre style={{ margin: 0, whiteSpace: 'pre-wrap', fontFamily: 'inherit', lineHeight: 1.8 }}>
                {data.revision_notes}
              </pre>
            </Section>
          )}
        </div>
      )}
    </div>
  )
}

function Section({ title, card, border, children }: { title: string; card: string; border: string; children: React.ReactNode }) {
  return (
    <div style={{ background: card, border: `1px solid ${border}`, borderRadius: 12, padding: '16px 20px' }}>
      <h3 style={{ margin: '0 0 12px', fontSize: 15, fontWeight: 700 }}>{title}</h3>
      {children}
    </div>
  )
}

function ttsBtn(bg: string): React.CSSProperties {
  return { padding: '8px 16px', borderRadius: 20, border: 'none', background: bg, color: '#fff', cursor: 'pointer', fontWeight: 600, fontSize: 13 }
}
