import { useEffect, useRef } from 'react'

// The book+particles image the user provided – stored as a URL reference
// Place the image at public/bg-book.jpg  (copy the uploaded image there)
// Falls back to a CSS gradient if the file doesn't exist
const BG_IMAGE = '/bg-book.jpg'

interface Particle {
  x: number; y: number; vx: number; vy: number
  size: number; opacity: number; color: string; life: number; maxLife: number
}

export function ParticleBackground() {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    let animId = 0
    const particles: Particle[] = []
    const COLORS = ['#00d4ff','#667eea','#a78bfa','#38bdf8','#7dd3fc','#c4b5fd']

    const resize = () => {
      canvas.width  = window.innerWidth
      canvas.height = window.innerHeight
    }
    resize()
    window.addEventListener('resize', resize)

    const spawn = () => {
      if (particles.length < 80) {
        const maxLife = 120 + Math.random() * 180
        particles.push({
          x: Math.random() * canvas.width,
          y: canvas.height + 10,
          vx: (Math.random() - 0.5) * 1.2,
          vy: -(0.4 + Math.random() * 1.2),
          size: 1.5 + Math.random() * 3,
          opacity: 0.4 + Math.random() * 0.6,
          color: COLORS[Math.floor(Math.random() * COLORS.length)],
          life: 0,
          maxLife,
        })
      }
    }

    let frame = 0
    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      frame++
      if (frame % 3 === 0) spawn()

      for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i]
        p.x += p.vx; p.y += p.vy; p.life++
        const progress = p.life / p.maxLife
        const alpha = p.opacity * (progress < 0.1 ? progress / 0.1 : progress > 0.8 ? (1 - progress) / 0.2 : 1)

        ctx.save()
        ctx.globalAlpha = alpha
        ctx.shadowBlur  = 12
        ctx.shadowColor = p.color
        ctx.fillStyle   = p.color
        ctx.beginPath()
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2)
        ctx.fill()

        // Draw connecting lines to nearby particles
        for (let j = i + 1; j < Math.min(i + 5, particles.length); j++) {
          const q = particles[j]
          const dx = p.x - q.x; const dy = p.y - q.y
          const dist = Math.sqrt(dx*dx + dy*dy)
          if (dist < 80) {
            ctx.strokeStyle = p.color
            ctx.lineWidth   = 0.4
            ctx.globalAlpha = alpha * (1 - dist / 80) * 0.5
            ctx.beginPath()
            ctx.moveTo(p.x, p.y)
            ctx.lineTo(q.x, q.y)
            ctx.stroke()
          }
        }
        ctx.restore()

        if (p.life >= p.maxLife || p.y < -20) particles.splice(i, 1)
      }
      animId = requestAnimationFrame(draw)
    }
    draw()

    return () => {
      cancelAnimationFrame(animId)
      window.removeEventListener('resize', resize)
    }
  }, [])

  return (
    <>
      {/* Background image layer */}
      <div style={{
        position: 'fixed', inset: 0, zIndex: 0,
        backgroundImage: `url(${BG_IMAGE})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center bottom',
        backgroundRepeat: 'no-repeat',
        filter: 'brightness(0.35) saturate(1.4)',
      }} />

      {/* Dark gradient overlay so text stays readable */}
      <div style={{
        position: 'fixed', inset: 0, zIndex: 1,
        background: 'linear-gradient(180deg, rgba(5,7,20,0.82) 0%, rgba(10,14,35,0.70) 50%, rgba(5,7,20,0.90) 100%)',
      }} />

      {/* Animated blue glow at centre-bottom (book spine area) */}
      <div style={{
        position: 'fixed', bottom: '-120px', left: '50%',
        transform: 'translateX(-50%)',
        width: 500, height: 300,
        background: 'radial-gradient(ellipse, rgba(0,212,255,0.18) 0%, transparent 70%)',
        zIndex: 2,
        animation: 'glow 4s ease-in-out infinite',
        pointerEvents: 'none',
      }} />

      {/* Canvas for floating particles */}
      <canvas ref={canvasRef} style={{
        position: 'fixed', inset: 0, zIndex: 3,
        pointerEvents: 'none',
      }} />
    </>
  )
}
