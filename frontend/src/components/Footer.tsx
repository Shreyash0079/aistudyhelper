export function Footer() {
  return (
    <footer style={{
      position: 'relative', zIndex: 10,
      borderTop: '1px solid rgba(0,212,255,0.15)',
      background: 'rgba(5,7,20,0.85)',
      backdropFilter: 'blur(20px)',
      WebkitBackdropFilter: 'blur(20px)',
      padding: '20px 24px',
      marginTop: 60,
      textAlign: 'center',
    }}>
      <div style={{ maxWidth: 920, margin: '0 auto', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
        {/* Glowing divider line */}
        <div style={{
          width: 120, height: 2, marginBottom: 8,
          background: 'linear-gradient(90deg, transparent, #00d4ff, #667eea, transparent)',
          borderRadius: 2,
        }} />

        {/* Made by */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <span style={{ fontSize: 20 }}>⚡</span>
          <span style={{
            fontSize: 15, fontWeight: 700, letterSpacing: 1,
            background: 'linear-gradient(135deg,#00d4ff,#667eea,#a78bfa)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
          }}>
            Made with ❤️ by
          </span>
          <span style={{
            fontSize: 17, fontWeight: 800, letterSpacing: 2,
            background: 'linear-gradient(135deg,#00d4ff,#38bdf8)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            textShadow: 'none',
            filter: 'drop-shadow(0 0 8px #00d4ff88)',
          }}>
            shri07
          </span>
          <span style={{ fontSize: 20 }}>🚀</span>
        </div>

        {/* Stack info */}
        <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', justifyContent: 'center', marginTop: 4 }}>
          {['⚛️ React', '🐍 FastAPI', '🎙️ Whisper', '🤖 Groq AI', '📄 ReportLab'].map(item => (
            <span key={item} style={{
              fontSize: 11, color: 'rgba(0,212,255,0.6)',
              padding: '3px 10px', borderRadius: 20,
              border: '1px solid rgba(0,212,255,0.2)',
              background: 'rgba(0,212,255,0.05)',
            }}>
              {item}
            </span>
          ))}
        </div>

        <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.25)', marginTop: 4 }}>
          © 2026 EduTube AI · AI-powered study workspace
        </div>
      </div>
    </footer>
  )
}
