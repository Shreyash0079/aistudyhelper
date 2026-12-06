import { useState, useCallback } from 'react'
import type { JobResponse, TranscriptData, Language } from './types'
import { submitVideo } from './api/client'
import { useJobPoller } from './hooks/useJobPoller'
import { TopBar } from './components/TopBar'
import { URLInput } from './components/URLInput'
import { StatusBadge } from './components/StatusBadge'
import { StudyWorkspace } from './components/StudyWorkspace'
import { ParticleBackground } from './components/ParticleBackground'
import { Footer } from './components/Footer'
import { useTheme } from './hooks/useTheme'

export default function App() {
  const { theme, toggleTheme } = useTheme()
  const [language, setLanguage] = useState<Language>('english')
  const [job, setJob]           = useState<JobResponse | null>(null)
  const [transcript, setTranscript] = useState<TranscriptData | null>(null)
  const [submitLoading, setSubmitLoading] = useState(false)
  const [submitError,   setSubmitError]   = useState<string | null>(null)

  const isDark = theme === 'dark'

  const handleJobUpdate = useCallback((updated: JobResponse) => {
    setJob(updated)
    if (updated.transcript) setTranscript(updated.transcript)
  }, [])

  useJobPoller(
    job && job.status !== 'ready' && job.status !== 'failed' ? job.job_id : null,
    handleJobUpdate,
  )

  const handleSubmit = async (url: string) => {
    setSubmitLoading(true); setSubmitError(null); setTranscript(null); setJob(null)
    try {
      const res = await submitVideo(url)
      setJob(res)
      if (res.transcript) setTranscript(res.transcript)
    } catch (e: unknown) {
      setSubmitError(e instanceof Error ? e.message : 'Failed to submit URL')
    } finally { setSubmitLoading(false) }
  }

  const retry = () => { if (job) handleSubmit(`https://www.youtube.com/watch?v=${job.video_id}`) }

  return (
    <div style={{ minHeight: '100vh', position: 'relative', color: '#e8f4ff', fontFamily: "'Inter','Segoe UI',sans-serif" }}>

      {/* ── Layered background ───────────────────────────────────────── */}
      <ParticleBackground />

      {/* ── All content above the background layers (z≥10) ──────────── */}
      <div style={{ position: 'relative', zIndex: 10 }}>
        <TopBar theme={theme} onToggleTheme={toggleTheme} language={language} onLanguageChange={setLanguage} isDark={isDark} />

        <div style={{ maxWidth: 940, margin: '0 auto', padding: '32px 16px 24px' }}>

          {/* ── Hero (only when no video loaded) ─────────────────────── */}
          {!transcript && (
            <div className="fade-in-up" style={{ textAlign: 'center', marginBottom: 48 }}>

              {/* 3D floating logo */}
              <div className="float-anim" style={{ marginBottom: 20 }}>
                <div style={{
                  display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
                  width: 100, height: 100, borderRadius: 28,
                  background: 'linear-gradient(135deg,#667eea22,#00d4ff22)',
                  border: '1.5px solid rgba(0,212,255,0.4)',
                  fontSize: 54,
                  boxShadow: '0 0 40px rgba(0,212,255,0.3), 0 0 80px rgba(102,126,234,0.2), inset 0 1px 0 rgba(255,255,255,0.1)',
                  animation: 'glow 3s ease-in-out infinite',
                }}>🎓</div>
              </div>

              {/* Title */}
              <h1 style={{
                fontSize: 'clamp(36px,6vw,58px)', fontWeight: 900,
                margin: '0 0 12px', lineHeight: 1.1, letterSpacing: -1,
              }}>
                <span style={{
                  background: 'linear-gradient(135deg,#ffffff 0%,#00d4ff 40%,#667eea 70%,#a78bfa 100%)',
                  WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent',
                  filter: 'drop-shadow(0 0 20px rgba(0,212,255,0.4))',
                }}>
                  EduTube AI
                </span>
              </h1>

              {/* Subtitle */}
              <p style={{
                fontSize: 17, color: 'rgba(0,212,255,0.75)',
                margin: '0 0 10px', letterSpacing: 0.3,
              }}>
                AI-Powered Study Workspace for YouTube Lectures
              </p>
              <p style={{ fontSize: 14, color: 'rgba(255,255,255,0.4)', margin: '0 0 36px' }}>
                Transcription · Summary · Chat · Quiz · PDF — in one place
              </p>

              {/* Feature chips */}
              <div style={{ display: 'flex', gap: 10, justifyContent: 'center', flexWrap: 'wrap', marginBottom: 36 }}>
                {[
                  { icon: '🎙️', label: 'Auto Transcript' },
                  { icon: '📝', label: 'AI Summary' },
                  { icon: '💬', label: 'Smart Chat' },
                  { icon: '🎓', label: 'Quiz Mode' },
                  { icon: '📥', label: 'PDF Export' },
                ].map(f => (
                  <div key={f.label} className="card-3d" style={{
                    padding: '8px 16px', borderRadius: 24,
                    background: 'rgba(0,212,255,0.08)',
                    border: '1px solid rgba(0,212,255,0.25)',
                    fontSize: 13, color: 'rgba(0,212,255,0.9)',
                    fontWeight: 600, cursor: 'default',
                    backdropFilter: 'blur(10px)',
                  }}>
                    {f.icon} {f.label}
                  </div>
                ))}
              </div>

              {/* Input card */}
              <div className="card-3d glow-anim" style={{
                maxWidth: 640, margin: '0 auto',
                background: 'rgba(5,7,20,0.80)',
                backdropFilter: 'blur(24px)',
                WebkitBackdropFilter: 'blur(24px)',
                borderRadius: 20, padding: '28px 28px 24px',
                border: '1.5px solid rgba(0,212,255,0.3)',
                boxShadow: '0 8px 40px rgba(0,212,255,0.12), 0 2px 8px rgba(0,0,0,0.6)',
              }}>
                <div style={{ fontSize: 13, color: 'rgba(0,212,255,0.6)', marginBottom: 14, letterSpacing: 0.5 }}>
                  🔗 PASTE YOUTUBE URL
                </div>
                <URLInput onSubmit={handleSubmit} loading={submitLoading} isDark={true} />
                <div style={{ marginTop: 14, fontSize: 12, color: 'rgba(255,255,255,0.3)', textAlign: 'center' }}>
                  Supports: youtube.com/watch · youtu.be · youtube.com/shorts
                </div>
              </div>
            </div>
          )}

          {/* ── Compact input row after video loads ──────────────────── */}
          {transcript && (
            <div style={{
              marginBottom: 20,
              background: 'rgba(5,7,20,0.75)',
              backdropFilter: 'blur(20px)',
              WebkitBackdropFilter: 'blur(20px)',
              borderRadius: 14, padding: '12px 18px',
              border: '1px solid rgba(0,212,255,0.2)',
              boxShadow: '0 2px 16px rgba(0,0,0,0.4)',
            }}>
              <URLInput onSubmit={handleSubmit} loading={submitLoading} isDark={true} compact />
            </div>
          )}

          {/* ── Error ────────────────────────────────────────────────── */}
          {submitError && (
            <div className="fade-in-up" style={{
              background: 'rgba(239,83,80,0.15)', border: '1px solid rgba(239,83,80,0.4)',
              color: '#ff8a80', padding: '12px 18px', borderRadius: 12, marginBottom: 16,
              backdropFilter: 'blur(10px)', fontWeight: 500, fontSize: 14,
            }}>
              ⚠️ {submitError}
            </div>
          )}

          {/* ── Job status ───────────────────────────────────────────── */}
          {job && job.status !== 'ready' && (
            <div className="fade-in-up" style={{
              background: 'rgba(5,7,20,0.80)',
              backdropFilter: 'blur(20px)', WebkitBackdropFilter: 'blur(20px)',
              borderRadius: 14, padding: '18px 22px', marginBottom: 20,
              border: '1px solid rgba(0,212,255,0.2)',
              boxShadow: '0 2px 16px rgba(0,0,0,0.4)',
            }}>
              <StatusBadge status={job.status} />
              {job.status === 'failed' && (
                <div style={{ marginTop: 14 }}>
                  <div style={{
                    color: '#ff8a80', background: 'rgba(239,83,80,0.12)',
                    padding: '10px 14px', borderRadius: 10, marginBottom: 12, fontSize: 14,
                    border: '1px solid rgba(239,83,80,0.3)',
                  }}>
                    {job.error || 'Processing failed'}
                  </div>
                  <button onClick={retry} className="btn-3d" style={neonBtn('#ef5350','#c62828')}>
                    🔄 Retry
                  </button>
                </div>
              )}
              {['queued','downloading','transcribing'].includes(job.status) && (
                <p style={{ margin: '10px 0 0', fontSize: 13, color: 'rgba(0,212,255,0.6)' }}>
                  ⚙️ Processing in background — this may take a few minutes…
                </p>
              )}
            </div>
          )}

          {/* ── Study workspace ──────────────────────────────────────── */}
          {transcript && (
            <div className="fade-in-up">
              <StudyWorkspace transcript={transcript} language={language} isDark={true} />
            </div>
          )}
        </div>

        <Footer />
      </div>
    </div>
  )
}

function neonBtn(c1: string, c2: string): React.CSSProperties {
  return {
    padding: '9px 20px', borderRadius: 10, border: 'none',
    background: `linear-gradient(135deg,${c1},${c2})`,
    color: '#fff', fontWeight: 700, cursor: 'pointer', fontSize: 14,
    boxShadow: `0 4px 15px ${c1}66`,
  }
}
