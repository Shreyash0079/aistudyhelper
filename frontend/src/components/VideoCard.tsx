import type { TranscriptData } from '../types'

function fmt(secs: number) {
  const h = Math.floor(secs/3600), m = Math.floor((secs%3600)/60), s = secs%60
  if (h>0) return `${h}:${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`
  return `${m}:${String(s).padStart(2,'0')}`
}

export function VideoCard({ data }: { data: TranscriptData; isDark: boolean }) {
  return (
    <div style={{ display:'flex', gap:16, alignItems:'flex-start' }}>
      {data.thumbnail && (
        <div style={{ position:'relative', flexShrink:0 }}>
          <img src={data.thumbnail} alt="thumb"
            style={{ width:140, borderRadius:10, objectFit:'cover', aspectRatio:'16/9',
              boxShadow:'0 4px 20px rgba(0,212,255,0.25)' }} />
          <div style={{
            position:'absolute', inset:0, borderRadius:10,
            background:'linear-gradient(135deg,rgba(0,212,255,0.1),transparent)',
            border:'1px solid rgba(0,212,255,0.3)',
          }} />
        </div>
      )}
      <div style={{ minWidth:0 }}>
        <h2 style={{ margin:'0 0 8px', fontSize:17, fontWeight:700, lineHeight:1.3, color:'#e8f4ff' }}>
          {data.title}
        </h2>
        <div style={{ display:'flex', flexWrap:'wrap', gap:12 }}>
          {[
            { icon:'📺', val: data.channel },
            { icon:'⏱',  val: fmt(data.duration) },
            { icon:'📝', val: `${data.segments.length} segments` },
          ].map(item => (
            <span key={item.icon} style={{
              fontSize:12, color:'rgba(0,212,255,0.7)',
              background:'rgba(0,212,255,0.08)',
              padding:'4px 10px', borderRadius:20,
              border:'1px solid rgba(0,212,255,0.2)',
            }}>
              {item.icon} {item.val}
            </span>
          ))}
        </div>
      </div>
    </div>
  )
}
