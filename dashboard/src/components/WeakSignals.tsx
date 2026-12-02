import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import type { WeakSignal } from '@/types'
import { CitationItem } from './CitationItem'

interface WeakSignalsProps {
  signals: WeakSignal[]
}

export function WeakSignals({ signals }: WeakSignalsProps) {
  const [open, setOpen] = useState(false)

  return (
    <section style={{ borderTop: '1px solid var(--rule)' }}>
      <button
        onClick={() => setOpen(o => !o)}
        aria-expanded={open}
        className="w-full flex items-center gap-2 px-8 py-4 text-left"
        style={{ background: open ? 'var(--footnote-bg)' : 'transparent', transition: 'background 100ms' }}
        onMouseEnter={e => { if (!open) (e.currentTarget as HTMLElement).style.background = '#f7f7f5' }}
        onMouseLeave={e => { if (!open) (e.currentTarget as HTMLElement).style.background = 'transparent' }}
      >
        <span style={{ color: 'var(--muted-light)' }}>
          {open ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
        </span>
        <span
          className="font-sans font-bold tracking-widest uppercase"
          style={{ fontSize: '9px', letterSpacing: '0.14em', color: 'var(--muted)' }}
        >
          Preliminary Findings
        </span>
        <span
          className="font-mono"
          style={{ fontSize: '10px', color: 'var(--muted-light)', marginLeft: '4px' }}
        >
          ({signals.length})
        </span>
        <span
          className="font-sans"
          style={{ fontSize: '10px', color: 'var(--muted-light)', marginLeft: '4px' }}
        >
          — Patterns observed in limited evidence — not yet confirmed
        </span>
      </button>

      {open && (
        <div style={{ background: 'var(--footnote-bg)', borderTop: '1px solid var(--rule)' }}>
          {signals.map((sig, i) => {
            const valid = sig.citations.filter(c => c.citation_valid !== false)
            return (
              <div
                key={i}
                style={{
                  padding: '12px 32px',
                  borderBottom: i < signals.length - 1 ? '1px solid var(--rule)' : 'none',
                }}
              >
                <p
                  className="font-sans font-bold"
                  style={{ fontSize: '12px', color: 'var(--charcoal)', marginBottom: '8px', lineHeight: '1.4' }}
                >
                  {sig.observation}
                </p>
                <div
                  className="font-sans"
                  style={{ fontSize: '9px', color: 'var(--muted)', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: '6px', fontWeight: 600 }}
                >
                  {valid.length} supporting source{valid.length !== 1 ? 's' : ''}
                </div>
                {valid.map((cit, j) => (
                  <CitationItem key={j} citation={cit} index={j} />
                ))}
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}
