import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.tsx'

const style = document.createElement('style')
style.textContent = `
  *, *::before, *::after { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body { font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; }

  /* Custom scrollbar */
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: #00d4ff55; border-radius: 3px; }
  ::-webkit-scrollbar-thumb:hover { background: #00d4ff; }

  /* ── Keyframes ─────────────────────────────────────────────────── */
  @keyframes pulse {
    0%,100% { opacity:1; transform:scale(1); }
    50%      { opacity:0.4; transform:scale(0.75); }
  }
  @keyframes bounce {
    0%,80%,100% { transform:translateY(0); opacity:1; }
    40%          { transform:translateY(-6px); opacity:0.6; }
  }
  @keyframes floatUp {
    0%   { transform:translateY(0px) scale(1);   opacity:0.8; }
    50%  { transform:translateY(-18px) scale(1.05); opacity:1; }
    100% { transform:translateY(0px) scale(1);   opacity:0.8; }
  }
  @keyframes glow {
    0%,100% { box-shadow: 0 0 20px #00d4ff44, 0 0 40px #667eea22; }
    50%      { box-shadow: 0 0 40px #00d4ff88, 0 0 80px #667eea55; }
  }
  @keyframes shimmer {
    0%   { background-position: -200% center; }
    100% { background-position:  200% center; }
  }
  @keyframes rotateSlow {
    from { transform: rotate(0deg); }
    to   { transform: rotate(360deg); }
  }
  @keyframes particleDrift {
    0%   { transform: translateY(0)   translateX(0)   scale(1);   opacity:0.6; }
    33%  { transform: translateY(-30px) translateX(15px)  scale(1.2); opacity:1;   }
    66%  { transform: translateY(-15px) translateX(-10px) scale(0.9); opacity:0.7; }
    100% { transform: translateY(0)   translateX(0)   scale(1);   opacity:0.6; }
  }
  @keyframes fadeInUp {
    from { opacity:0; transform:translateY(30px); }
    to   { opacity:1; transform:translateY(0); }
  }
  @keyframes tilt3d {
    0%,100% { transform: perspective(800px) rotateX(0deg) rotateY(0deg); }
    25%     { transform: perspective(800px) rotateX(2deg) rotateY(3deg); }
    75%     { transform: perspective(800px) rotateX(-2deg) rotateY(-3deg); }
  }
  @keyframes borderGlow {
    0%,100% { border-color: #00d4ff44; }
    50%     { border-color: #00d4ffcc; }
  }
  @keyframes typewriter {
    from { width: 0; }
    to   { width: 100%; }
  }

  /* ── Utility classes ───────────────────────────────────────────── */
  .card-3d {
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    transform-style: preserve-3d;
  }
  .card-3d:hover {
    transform: perspective(800px) translateY(-6px) rotateX(2deg) scale(1.01);
    box-shadow: 0 20px 60px rgba(0,212,255,0.25), 0 8px 24px rgba(0,0,0,0.5) !important;
  }
  .btn-3d {
    transition: all 0.2s ease;
    transform-style: preserve-3d;
  }
  .btn-3d:hover:not(:disabled) {
    transform: perspective(400px) translateY(-3px) rotateX(5deg) scale(1.03);
    box-shadow: 0 8px 25px rgba(102,126,234,0.6), 0 3px 8px rgba(0,0,0,0.3) !important;
  }
  .btn-3d:active:not(:disabled) {
    transform: perspective(400px) translateY(1px) rotateX(-2deg) scale(0.98);
  }
  .tab-btn {
    transition: all 0.2s ease;
  }
  .tab-btn:hover {
    transform: translateY(-2px);
    background: rgba(102,126,234,0.15) !important;
  }
  .float-anim { animation: floatUp 4s ease-in-out infinite; }
  .glow-anim  { animation: glow 3s ease-in-out infinite; }
  .fade-in-up { animation: fadeInUp 0.6s ease forwards; }

  /* Glassmorphism */
  .glass {
    background: rgba(15,17,30,0.75) !important;
    backdrop-filter: blur(20px) saturate(1.5);
    -webkit-backdrop-filter: blur(20px) saturate(1.5);
    border: 1px solid rgba(0,212,255,0.2) !important;
  }
  .glass-light {
    background: rgba(255,255,255,0.15) !important;
    backdrop-filter: blur(20px) saturate(1.5);
    -webkit-backdrop-filter: blur(20px) saturate(1.5);
    border: 1px solid rgba(255,255,255,0.3) !important;
  }

  /* Neon text */
  .neon-text {
    text-shadow: 0 0 10px #00d4ff, 0 0 20px #00d4ff66, 0 0 40px #667eea44;
  }
  .neon-border {
    animation: borderGlow 2s ease-in-out infinite;
  }

  /* Input focus glow */
  input:focus, textarea:focus {
    border-color: #00d4ff !important;
    box-shadow: 0 0 0 3px rgba(0,212,255,0.15), 0 0 20px rgba(0,212,255,0.1) !important;
  }

  /* Radio accent */
  input[type=radio] { accent-color: #667eea; }
`
document.head.appendChild(style)

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
