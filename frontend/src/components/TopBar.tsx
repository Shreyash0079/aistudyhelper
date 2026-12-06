import { useState, useRef, useEffect } from 'react'
import type { Language } from '../types'
import type { Theme } from '../hooks/useTheme'

interface Props {
  theme: Theme
  onToggleTheme: () => void
  language: Language
  onLanguageChange: (l: Language) => void
  isDark: boolean
}

const LANGS: { value: Language; flag: string; label: string }[] = [
  { value: 'english', flag: '🇬🇧', label: 'English' },
  { value: 'hindi',   flag: '🇮🇳', label: 'हिंदी'   },
  { value: 'marathi', flag: '🟠',  label: 'मराठी'   },
]

export function TopBar({ theme, onToggleTheme, language, onLanguageChange }: Props) {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)
  const current = LANGS.find(l => l.value === language)!

  // close on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  return (
    <header style={{
      position: 'sticky', top: 0, zIndex: 100,
      background: 'rgba(5,7,20,0.85)',
      backdropFilter: 'blur(24px)',
      WebkitBackdropFilter: 'blur(24px)',
      borderBottom: '1px solid rgba(0,212,255,0.18)',
      boxShadow: '0 2px 20px rgba(0,0,0,0.5)',
    }}>
      <div style={{
        maxWidth: 940, margin: '0 auto', padding: '0 20px',
        height: 60, display: 'flex', alignItems: 'center', gap: 14,
      }}>

        {/* Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexShrink: 0 }}>
          <div style={{
            width: 34, height: 34, borderRadius: 9,
            background: 'linear-gradient(135deg,#667eea,#00d4ff)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: 18,
            boxShadow: '0 0 14px rgba(0,212,255,0.5)',
          }}>🎓</div>
          <span style={{
            fontWeight: 900, fontSize: 19, letterSpacing: 0.3,
            background: 'linear-gradient(135deg,#00d4ff,#667eea,#a78bfa)',
            WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent',
          }}>
            EduTube AI
          </span>
        </div>

        <div style={{ flex: 1 }} />

        {/* ── Language burger dropdown ───────────────────── */}
        <div ref={ref} style={{ position: 'relative' }}>
          <button
            onClick={() => setOpen(o => !o)}
            style={{
              display: 'flex', alignItems: 'center', gap: 7,
              padding: '7px 12px', borderRadius: 10,
              border: '1px solid rgba(0,212,255,0.3)',
              background: open ? 'rgba(0,212,255,0.12)' : 'rgba(0,212,255,0.06)',
              color: '#00d4ff', cursor: 'pointer',
              fontSize: 13, fontWeight: 700, letterSpacing: 0.3,
              transition: 'all 0.15s',
            }}
          >
            {/* hamburger lines */}
            <span style={{ display:'flex', flexDirection:'column', gap:3.5, width:16 }}>
              {[0,1,2].map(i => (
                <span key={i} style={{
                  display: 'block', height: 2, borderRadius: 2,
                  background: '#00d4ff',
                  width: i === 1 ? 10 : 16,
                  transition: 'width 0.2s',
                }} />
              ))}
            </span>
            <span>{current.flag} {current.label}</span>
            <span style={{
              fontSize: 10, opacity: 0.7,
              transform: open ? 'rotate(180deg)' : 'none',
              transition: 'transform 0.2s',
              display: 'inline-block',
            }}>▼</span>
          </button>

          {/* Dropdown panel */}
          {open && (
            <div style={{
              position: 'absolute', top: 'calc(100% + 8px)', right: 0,
              background: 'rgba(5,7,20,0.96)',
              backdropFilter: 'blur(20px)',
              WebkitBackdropFilter: 'blur(20px)',
              border: '1px solid rgba(0,212,255,0.25)',
              borderRadius: 12,
              overflow: 'hidden',
              minWidth: 150,
              boxShadow: '0 8px 30px rgba(0,0,0,0.6), 0 0 20px rgba(0,212,255,0.1)',
              zIndex: 200,
              animation: 'fadeInUp 0.15s ease',
            }}>
              {LANGS.map((l, i) => (
                <button
                  key={l.value}
                  onClick={() => { onLanguageChange(l.value); setOpen(false) }}
                  style={{
                    display: 'flex', alignItems: 'center', gap: 10,
                    width: '100%', padding: '11px 16px',
                    border: 'none',
                    borderBottom: i < LANGS.length - 1 ? '1px solid rgba(0,212,255,0.08)' : 'none',
                    background: language === l.value
                      ? 'rgba(0,212,255,0.12)'
                      : 'transparent',
                    color: language === l.value ? '#00d4ff' : 'rgba(255,255,255,0.75)',
                    cursor: 'pointer', fontSize: 14, fontWeight: language === l.value ? 700 : 400,
                    textAlign: 'left',
                    transition: 'background 0.15s',
                  }}
                  onMouseEnter={e => (e.currentTarget.style.background = 'rgba(0,212,255,0.08)')}
                  onMouseLeave={e => (e.currentTarget.style.background = language === l.value ? 'rgba(0,212,255,0.12)' : 'transparent')}
                >
                  <span style={{ fontSize: 18 }}>{l.flag}</span>
                  <span>{l.label}</span>
                  {language === l.value && <span style={{ marginLeft:'auto', fontSize:11, color:'#00d4ff' }}>✓</span>}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Theme toggle */}
        <button onClick={onToggleTheme} title="Toggle theme"
          style={{
            width: 38, height: 38, borderRadius: 10,
            border: '1px solid rgba(0,212,255,0.25)',
            background: 'rgba(0,212,255,0.06)',
            cursor: 'pointer', fontSize: 17,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            flexShrink: 0, transition: 'all 0.15s',
          }}>
          {theme === 'dark' ? '☀️' : '🌙'}
        </button>

      </div>
    </header>
  )
}
