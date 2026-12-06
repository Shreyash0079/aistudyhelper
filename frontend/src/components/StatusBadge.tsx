import type { JobStatus } from '../types'

const CFG: Record<JobStatus,{label:string;color:string;bg:string}> = {
  queued:       { label:'Queued',              color:'#ffa726', bg:'rgba(255,167,38,0.12)' },
  downloading:  { label:'Downloading audio…', color:'#29b6f6', bg:'rgba(41,182,246,0.12)' },
  transcribing: { label:'Transcribing…',      color:'#66bb6a', bg:'rgba(102,187,106,0.12)' },
  ready:        { label:'Ready',              color:'#66bb6a', bg:'rgba(102,187,106,0.12)' },
  failed:       { label:'Failed',             color:'#ef5350', bg:'rgba(239,83,80,0.12)' },
}

export function StatusBadge({ status }: { status: JobStatus }) {
  const c = CFG[status]
  const pulsing = ['queued','downloading','transcribing'].includes(status)
  return (
    <span style={{
      display:'inline-flex', alignItems:'center', gap:8,
      padding:'8px 16px', borderRadius:24,
      background:c.bg, border:`1px solid ${c.color}44`,
      color:c.color, fontWeight:700, fontSize:14,
      boxShadow:`0 0 12px ${c.color}22`,
    }}>
      <span style={{
        width:9, height:9, borderRadius:'50%', background:c.color,
        display:'inline-block', flexShrink:0,
        boxShadow:`0 0 8px ${c.color}`,
        animation: pulsing ? 'pulse 1.4s ease-in-out infinite' : 'none',
      }} />
      {status==='queued'       && '⏳ '}
      {status==='downloading'  && '⬇️ '}
      {status==='transcribing' && '🎙️ '}
      {status==='ready'        && '✅ '}
      {status==='failed'       && '❌ '}
      {c.label}
    </span>
  )
}
