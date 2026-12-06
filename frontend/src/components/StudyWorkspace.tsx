import { useState, useRef, useCallback } from 'react'
import type { TranscriptData, Language } from '../types'
import { VideoCard }     from './VideoCard'
import { TranscriptTab } from './TranscriptTab'
import { SummaryTab }    from './SummaryTab'
import { ChatTab }       from './ChatTab'
import { QuizTab }       from './QuizTab'
import { NotesTab }      from './NotesTab'
import { downloadPDF }   from '../api/client'

type Tab = 'summary' | 'transcript' | 'chat' | 'quiz' | 'notes'

const TABS: { id: Tab; icon: string; label: string }[] = [
  { id: 'summary',    icon: '📝', label: 'Summary'    },
  { id: 'transcript', icon: '📄', label: 'Transcript' },
  { id: 'chat',       icon: '💬', label: 'Chat'       },
  { id: 'quiz',       icon: '🎓', label: 'Quiz'       },
  { id: 'notes',      icon: '✏️', label: 'Notes'      },
]

interface Props { transcript: TranscriptData; language: Language; isDark: boolean }

export function StudyWorkspace({ transcript, language }: Props) {
  const [tab,         setTab]         = useState<Tab>('summary')
  const [quizSession, setQuizSession] = useState<string | undefined>()
  const [pdfLoading,  setPdfLoading]  = useState(false)
  const [pdfError,    setPdfError]    = useState<string | null>(null)
  const playerRef = useRef<HTMLIFrameElement>(null)

  const seek = useCallback((s: number) => {
    playerRef.current?.contentWindow?.postMessage(
      JSON.stringify({ event:'command', func:'seekTo', args:[s,true] }), '*'
    )
  }, [])

  const getPDF = async () => {
    setPdfLoading(true); setPdfError(null)
    try { await downloadPDF(transcript.video_id, language, quizSession) }
    catch (e: unknown) { setPdfError(e instanceof Error ? e.message : 'PDF failed') }
    finally { setPdfLoading(false) }
  }

  const glassCard: React.CSSProperties = {
    background: 'rgba(5,7,20,0.78)',
    backdropFilter: 'blur(24px) saturate(1.4)',
    WebkitBackdropFilter: 'blur(24px) saturate(1.4)',
    border: '1px solid rgba(0,212,255,0.18)',
    borderRadius: 18,
    boxShadow: '0 8px 40px rgba(0,0,0,0.5), 0 1px 0 rgba(0,212,255,0.1)',
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>

      {/* Video info */}
      <div className="card-3d" style={glassCard}>
        <div style={{ padding: '18px 22px' }}>
          <VideoCard data={transcript} isDark={true} />
        </div>
      </div>

      {/* Player */}
      <div className="card-3d" style={{ borderRadius: 16, overflow: 'hidden', boxShadow: '0 8px 40px rgba(0,212,255,0.15), 0 4px 16px rgba(0,0,0,0.6)', border: '1px solid rgba(0,212,255,0.2)' }}>
        <iframe ref={playerRef}
          src={`https://www.youtube.com/embed/${transcript.video_id}?enablejsapi=1`}
          title="YouTube" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture"
          allowFullScreen
          style={{ width:'100%', aspectRatio:'16/9', border:'none', display:'block' }}
        />
      </div>

      {/* Tab card */}
      <div style={{ ...glassCard, overflow: 'hidden' }}>

        {/* Tab row */}
        <div style={{
          display: 'flex', borderBottom: '1px solid rgba(0,212,255,0.15)',
          overflowX: 'auto', background: 'rgba(0,0,0,0.3)',
        }}>
          {TABS.map(t => (
            <button key={t.id} onClick={() => setTab(t.id)}
              className="tab-btn"
              style={{
                flex: 1, minWidth: 80, padding: '14px 8px',
                border: 'none',
                borderBottom: tab === t.id ? '2px solid #00d4ff' : '2px solid transparent',
                background: tab === t.id ? 'rgba(0,212,255,0.1)' : 'transparent',
                color: tab === t.id ? '#00d4ff' : 'rgba(255,255,255,0.45)',
                fontWeight: tab === t.id ? 700 : 500,
                cursor: 'pointer', fontSize: 12, letterSpacing: 0.3,
                transition: 'all 0.2s',
                marginBottom: -1,
              }}>
              <span style={{ display:'block', fontSize:20, marginBottom:3 }}>{t.icon}</span>
              {t.label}
            </button>
          ))}

          {/* PDF button */}
          <div style={{
            display:'flex', alignItems:'center', padding:'0 16px',
            borderLeft:'1px solid rgba(0,212,255,0.15)', flexShrink:0,
          }}>
            <button onClick={getPDF} disabled={pdfLoading} className="btn-3d"
              style={{
                padding:'7px 16px', borderRadius:20, border:'none',
                background: pdfLoading ? 'rgba(255,255,255,0.1)' : 'linear-gradient(135deg,#ef5350,#b71c1c)',
                color: pdfLoading ? 'rgba(255,255,255,0.4)' : '#fff',
                fontWeight:700, cursor: pdfLoading ? 'not-allowed' : 'pointer',
                fontSize:12, whiteSpace:'nowrap',
                boxShadow: pdfLoading ? 'none' : '0 2px 12px rgba(239,83,80,0.5)',
              }}>
              {pdfLoading ? '⏳…' : '📥 PDF'}
            </button>
          </div>
        </div>

        {pdfError && (
          <div style={{ background:'rgba(239,83,80,0.15)', color:'#ff8a80', padding:'8px 20px', fontSize:13, borderBottom:'1px solid rgba(239,83,80,0.3)' }}>
            ⚠️ {pdfError}
          </div>
        )}

        {/* Tab content */}
        <div style={{ padding:'22px 24px' }}>
          {tab==='summary'    && <SummaryTab    videoId={transcript.video_id} language={language} isDark={true} />}
          {tab==='transcript' && <TranscriptTab segments={transcript.segments} videoId={transcript.video_id} onSeek={seek} isDark={true} />}
          {tab==='chat'       && <ChatTab       videoId={transcript.video_id} onSeek={seek} isDark={true} />}
          {tab==='quiz'       && <QuizTab       videoId={transcript.video_id} language={language} isDark={true} onSeek={seek} onSessionCreated={setQuizSession} />}
          {tab==='notes'      && <NotesTab      videoId={transcript.video_id} isDark={true} />}
        </div>
      </div>
    </div>
  )
}
