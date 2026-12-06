import { useState, useRef, useEffect } from 'react'
import type { ChatMessage } from '../types'
import { sendChat } from '../api/client'
import { TimestampLink, fmt } from './TimestampLink'

interface Props { videoId: string; onSeek?: (s: number) => void; isDark: boolean }

export function ChatTab({ videoId, onSeek, isDark }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput]       = useState('')
  const [loading, setLoading]   = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef  = useRef<HTMLInputElement>(null)

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages])

  const send = async () => {
    const q = input.trim()
    if (!q || loading) return
    const userMsg: ChatMessage = { role: 'user', content: q }
    const next = [...messages, userMsg]
    setMessages(next); setInput(''); setLoading(true)
    try {
      const res = await sendChat(videoId, q, messages)
      setMessages([...next, { role: 'assistant', content: res.answer, citations: res.citations, insufficient_evidence: res.insufficient_evidence }])
    } catch (e: unknown) {
      setMessages([...next, { role: 'assistant', content: `❌ ${e instanceof Error ? e.message : 'Error'}` }])
    } finally {
      setLoading(false)
      setTimeout(() => inputRef.current?.focus(), 50)
    }
  }

  const bubbleBg = (role: string) =>
    role === 'user'
      ? 'linear-gradient(135deg,#667eea,#764ba2)'
      : (isDark ? '#252842' : '#f0f2ff')
  const bubbleColor = (role: string) => role === 'user' ? '#fff' : (isDark ? '#e8eaf6' : '#1a1a2e')
  const inputBg = isDark ? '#0f1117' : '#f8f9ff'
  const border  = isDark ? '#3d4175' : '#d0d5e8'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 520 }}>
      <div style={{ flex: 1, overflowY: 'auto', paddingRight: 4, marginBottom: 12 }}>
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', marginTop: 60, opacity: 0.5 }}>
            <div style={{ fontSize: 40, marginBottom: 8 }}>💬</div>
            <p>Ask anything about this lecture…</p>
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} style={{ display: 'flex', justifyContent: m.role === 'user' ? 'flex-end' : 'flex-start', marginBottom: 12 }}>
            <div style={{ maxWidth: '82%' }}>
              <div style={{
                background: bubbleBg(m.role), color: bubbleColor(m.role),
                padding: '11px 16px', borderRadius: m.role === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                lineHeight: 1.65, fontSize: 14,
              }}>
                {m.content}
              </div>
              {m.insufficient_evidence && (
                <div style={{ fontSize: 12, color: '#f57c00', marginTop: 4, paddingLeft: 4 }}>
                  ⚠️ The transcript may not contain enough evidence to fully answer this.
                </div>
              )}
              {m.citations && m.citations.length > 0 && (
                <div style={{ marginTop: 6, display: 'flex', flexDirection: 'column', gap: 4 }}>
                  {m.citations.map(c => (
                    <div key={c.segment_id} style={{ fontSize: 12, opacity: 0.85, display: 'flex', alignItems: 'center', gap: 6 }}>
                      <TimestampLink videoId={videoId} start={c.start} onSeek={onSeek}
                        label={`📍 Watch at ${fmt(c.start)}`} />
                      <span style={{ opacity: 0.7 }}>— {c.text_preview.slice(0,70)}…</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div style={{ display: 'flex', justifyContent: 'flex-start', marginBottom: 12 }}>
            <div style={{ background: isDark ? '#252842' : '#f0f2ff', padding: '11px 16px', borderRadius: '16px 16px 16px 4px' }}>
              <span style={{ display: 'inline-flex', gap: 4 }}>
                {[0,1,2].map(j => <span key={j} style={{ width: 7, height: 7, borderRadius: 4, background: '#667eea', display: 'inline-block', animation: `bounce 1s ${j*0.2}s infinite` }} />)}
              </span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      <div style={{ display: 'flex', gap: 8 }}>
        <input
          ref={inputRef}
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && send()}
          disabled={loading}
          placeholder="Ask about the lecture…"
          style={{
            flex: 1, padding: '11px 16px', borderRadius: 10, fontSize: 14,
            border: `1.5px solid ${border}`, background: inputBg,
            color: isDark ? '#e8eaf6' : '#1a1a2e', outline: 'none',
          }}
        />
        <button onClick={send} disabled={loading || !input.trim()} style={{
          padding: '11px 20px', borderRadius: 10, border: 'none',
          background: loading ? '#888' : 'linear-gradient(135deg,#667eea,#764ba2)',
          color: '#fff', fontWeight: 700, cursor: loading ? 'not-allowed' : 'pointer',
          boxShadow: '0 2px 8px rgba(102,126,234,0.35)',
        }}>Send</button>
      </div>
    </div>
  )
}
