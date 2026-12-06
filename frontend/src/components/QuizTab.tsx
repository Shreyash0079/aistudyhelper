import { useState } from 'react'
import type { QuizSession, QuizResult, Language } from '../types'
import { generateQuiz, submitQuiz } from '../api/client'
import { TimestampLink, fmt } from './TimestampLink'
import { useTTS } from '../hooks/useTTS'

interface Props {
  videoId: string; language: Language; isDark: boolean
  onSeek?: (s: number) => void
  onSessionCreated?: (id: string) => void
}

export function QuizTab({ videoId, language, isDark, onSeek, onSessionCreated }: Props) {
  const [session,  setSession]  = useState<QuizSession | null>(null)
  const [selected, setSelected] = useState<Record<string, string>>({})
  const [result,   setResult]   = useState<QuizResult | null>(null)
  const [loading,  setLoading]  = useState(false)
  const [error,    setError]    = useState<string | null>(null)
  const [current,  setCurrent]  = useState(0)
  const tts = useTTS(language)

  const card   = isDark ? '#252842' : '#f8f9ff'
  const border = isDark ? '#3d4175' : '#e0e4f5'
  const sub    = isDark ? '#9e9eb8' : '#6b7280'

  const start = async () => {
    setLoading(true); setError(null); setResult(null); setSelected({}); setCurrent(0)
    try {
      const s = await generateQuiz(videoId, 5)
      setSession(s); onSessionCreated?.(s.session_id)
    } catch (e: unknown) { setError(e instanceof Error ? e.message : 'Failed to generate quiz') }
    finally { setLoading(false) }
  }

  const submit = async () => {
    if (!session) return
    setLoading(true)
    try { setResult(await submitQuiz(session.session_id, selected)) }
    catch (e: unknown) { setError(e instanceof Error ? e.message : 'Submit failed') }
    finally { setLoading(false) }
  }

  const readQ = () => {
    if (!session) return
    const q = session.questions[current]
    tts.speak(`Question ${current + 1}: ${q.question}. Options: ${q.options.map(o => `${o.id}: ${o.text}`).join('. ')}`)
  }

  // ── Start screen ──────────────────────────────────────────────────────────
  if (!session) return (
    <div style={{ textAlign: 'center', padding: '40px 0' }}>
      <div style={{ fontSize: 56, marginBottom: 12 }}>🎓</div>
      <p style={{ color: sub, marginBottom: 24 }}>Test your understanding with AI-generated MCQs grounded in the transcript.</p>
      {error && <div style={{ color: '#c62828', background: '#fce8e6', padding: '10px 16px', borderRadius: 10, marginBottom: 16, fontWeight: 500 }}>⚠️ {error}</div>}
      <button onClick={start} disabled={loading} style={gradBtn(loading)}>
        {loading ? '⏳ Generating questions…' : '🚀 Start Quiz (5 questions)'}
      </button>
    </div>
  )

  // ── Result screen ─────────────────────────────────────────────────────────
  if (result) {
    const pct   = result.percentage
    const color = pct >= 70 ? '#388e3c' : pct >= 40 ? '#f57c00' : '#d32f2f'
    return (
      <div>
        <div style={{ textAlign: 'center', marginBottom: 28, padding: '24px 0' }}>
          <div style={{ fontSize: 64, fontWeight: 800, color }}>{pct}%</div>
          <div style={{ fontSize: 20, color: sub }}>{result.correct}/{result.total} correct</div>
          <div style={{ marginTop: 6, fontSize: 15 }}>
            {pct === 100 ? '🏆 Perfect score!' : pct >= 70 ? '🎉 Great job!' : pct >= 40 ? '📚 Keep studying!' : '💪 Review the material and try again.'}
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 20 }}>
          {result.review.map(item => (
            <div key={item.question_id} style={{
              padding: '14px 18px', borderRadius: 12,
              background: item.is_correct ? (isDark ? '#1b2e1b' : '#e8f5e9') : (isDark ? '#2e1b1b' : '#fce8e6'),
              border: `1px solid ${item.is_correct ? '#4caf50' : '#ef5350'}`,
            }}>
              <div style={{ fontWeight: 600, marginBottom: 6, fontSize: 14 }}>
                {item.is_correct ? '✅' : '❌'} Q{item.question_id + 1}: {item.question}
              </div>
              {!item.is_correct && (
                <div style={{ fontSize: 13, marginBottom: 4 }}>
                  Your answer: <strong>{item.your_answer ?? '—'}</strong> &nbsp;|&nbsp; Correct: <strong style={{ color: '#43a047' }}>{item.correct_answer}</strong>
                </div>
              )}
              <div style={{ fontSize: 13, opacity: 0.8 }}>💡 {item.explanation}</div>
              {item.source_start != null && (
                <div style={{ marginTop: 6, fontSize: 12 }}>
                  <TimestampLink videoId={videoId} start={item.source_start} onSeek={onSeek} label={`📍 Source at ${fmt(item.source_start)}`} />
                </div>
              )}
            </div>
          ))}
        </div>
        <button onClick={start} style={gradBtn(false)}>🔄 New Quiz</button>
      </div>
    )
  }

  // ── Question screen ───────────────────────────────────────────────────────
  const q      = session.questions[current]
  const isLast = current === session.questions.length - 1

  return (
    <div>
      {/* Progress */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
        <span style={{ fontSize: 13, color: sub }}>Question {current + 1} of {session.questions.length}</span>
        <div style={{ display: 'flex', gap: 6 }}>
          <button onClick={readQ} disabled={tts.speaking} style={{ padding: '5px 12px', borderRadius: 20, border: 'none', background: isDark ? '#2d3150' : '#e8eaf0', color: isDark ? '#c5c8e8' : '#3d4175', cursor: 'pointer', fontSize: 12, fontWeight: 600 }}>🔊 Read Q</button>
          {tts.speaking && <button onClick={tts.stop} style={{ padding: '5px 12px', borderRadius: 20, border: 'none', background: '#ef5350', color: '#fff', cursor: 'pointer', fontSize: 12 }}>⏹</button>}
        </div>
      </div>

      {/* Progress bar */}
      <div style={{ height: 4, background: isDark ? '#2d3150' : '#e0e4f5', borderRadius: 2, marginBottom: 20 }}>
        <div style={{ height: 4, width: `${((current + 1) / session.questions.length) * 100}%`, background: 'linear-gradient(90deg,#667eea,#764ba2)', borderRadius: 2, transition: 'width 0.3s' }} />
      </div>

      {tts.error && <div style={{ color: '#f57c00', fontSize: 12, marginBottom: 8 }}>⚠️ {tts.error}</div>}

      <div style={{ fontWeight: 700, fontSize: 16, lineHeight: 1.6, marginBottom: 18 }}>{q.question}</div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginBottom: 22 }}>
        {q.options.map(opt => {
          const chosen = selected[String(current)] === opt.id
          return (
            <label key={opt.id} style={{
              display: 'flex', gap: 12, alignItems: 'center',
              padding: '12px 16px', borderRadius: 10, cursor: 'pointer',
              border: `2px solid ${chosen ? '#667eea' : border}`,
              background: chosen ? (isDark ? '#2d3461' : '#eff1ff') : card,
              transition: 'all 0.15s',
            }}>
              <input type="radio" name={`q${current}`} checked={chosen}
                onChange={() => setSelected(s => ({ ...s, [String(current)]: opt.id }))}
                style={{ accentColor: '#667eea', width: 16, height: 16 }} />
              <span style={{ fontWeight: 600, color: '#667eea', minWidth: 20 }}>{opt.id}.</span>
              <span style={{ fontSize: 14 }}>{opt.text}</span>
            </label>
          )
        })}
      </div>

      <div style={{ display: 'flex', gap: 10 }}>
        {current > 0 && (
          <button onClick={() => setCurrent(n => n - 1)} style={{ padding: '10px 20px', borderRadius: 10, border: `1.5px solid ${border}`, background: 'transparent', color: isDark ? '#e8eaf6' : '#1a1a2e', cursor: 'pointer', fontWeight: 600 }}>← Back</button>
        )}
        {!isLast && (
          <button onClick={() => setCurrent(n => n + 1)} style={gradBtn(false)}>Next →</button>
        )}
        {isLast && (
          <button onClick={submit} disabled={loading} style={gradBtn(loading, '#43a047', '#2e7d32')}>
            {loading ? '⏳ Submitting…' : '✅ Submit Quiz'}
          </button>
        )}
      </div>
      {error && <div style={{ color: '#c62828', marginTop: 10, fontSize: 14 }}>⚠️ {error}</div>}
    </div>
  )
}

function gradBtn(loading: boolean, c1 = '#667eea', c2 = '#764ba2'): React.CSSProperties {
  return {
    padding: '10px 24px', borderRadius: 10, border: 'none',
    background: loading ? '#888' : `linear-gradient(135deg,${c1},${c2})`,
    color: '#fff', fontWeight: 700, cursor: loading ? 'not-allowed' : 'pointer',
    boxShadow: loading ? 'none' : '0 2px 8px rgba(102,126,234,0.35)',
    fontSize: 14,
  }
}
