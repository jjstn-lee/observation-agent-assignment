import { useEffect, useRef, useState } from 'react'
import { X } from 'lucide-react'
import { useArtifactViewer } from '@/context/ArtifactViewerContext'

interface ParsedArtifact {
  to: string
  from: string
  subject: string
  body: string
}

function parseArtifact(raw: string): ParsedArtifact {
  const lines = raw.split('\n')
  const headers: Record<string, string> = {}
  let bodyStartIdx = 0

  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^\*\*([^*]+):\*\*\s*(.*)$/)
    if (m) {
      headers[m[1].toLowerCase()] = m[2].trim()
    } else if (lines[i].trim() === '---') {
      bodyStartIdx = i + 1
      break
    }
  }

  return {
    to: headers['to'] ?? '',
    from: headers['from'] ?? '',
    subject: headers['subject'] ?? '',
    body: lines.slice(bodyStartIdx).join('\n').trim(),
  }
}

// Render the email body: bold **Label:** lines become label+text rows
function ArtifactBody({ body }: { body: string }) {
  const paragraphs = body.split(/\n\n+/)

  return (
    <div>
      {paragraphs.map((p, i) => {
        const labelMatch = p.match(/^\*\*([^*]+):\*\*\s*([\s\S]*)$/)
        if (labelMatch) {
          return (
            <p
              key={i}
              className="font-sans"
              style={{ fontSize: '12px', lineHeight: '1.75', margin: '0 0 14px', color: 'var(--charcoal)' }}
            >
              <span
                style={{
                  fontWeight: 700,
                  letterSpacing: '0.08em',
                  textTransform: 'uppercase',
                  fontSize: '9px',
                  color: 'var(--charcoal)',
                }}
              >
                {labelMatch[1]}:&nbsp;
              </span>
              {labelMatch[2].trim()}
            </p>
          )
        }
        return (
          <p
            key={i}
            className="font-sans"
            style={{ fontSize: '12px', lineHeight: '1.75', margin: '0 0 14px', color: 'var(--charcoal)' }}
          >
            {p}
          </p>
        )
      })}
    </div>
  )
}

const META_KEYS = ['to', 'from', 'subject'] as const

export function ArtifactViewer() {
  const { viewerState, closeArtifact } = useArtifactViewer()
  const [raw, setRaw] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [fetchError, setFetchError] = useState<string | null>(null)
  const panelRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!viewerState) { setRaw(null); return }
    setLoading(true)
    setFetchError(null)
    setRaw(null)
    fetch(`/api/artifact/${viewerState.processId}`)
      .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.text() })
      .then(text => setRaw(text))
      .catch(e => setFetchError(String(e)))
      .finally(() => setLoading(false))
  }, [viewerState?.processId])

  useEffect(() => {
    document.body.style.overflow = viewerState ? 'hidden' : ''
    return () => { document.body.style.overflow = '' }
  }, [viewerState])

  useEffect(() => {
    if (!viewerState) return
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') closeArtifact() }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [viewerState, closeArtifact])

  useEffect(() => {
    if (!viewerState) return
    const id = setTimeout(() => panelRef.current?.focus(), 20)
    return () => clearTimeout(id)
  }, [viewerState])

  if (!viewerState) return null

  const parsed = raw ? parseArtifact(raw) : null
  const metaValues: Record<typeof META_KEYS[number], string> = {
    to: parsed?.to ?? '',
    from: parsed?.from ?? '',
    subject: parsed?.subject ?? '',
  }

  return (
    <div
      style={{
        position: 'fixed', inset: 0, zIndex: 1000,
        background: 'rgba(8, 18, 32, 0.74)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        padding: '32px 24px',
        animation: 'artifact-backdrop-in 140ms ease-out both',
      }}
      onClick={e => { if (e.target === e.currentTarget) closeArtifact() }}
      role="dialog"
      aria-modal="true"
      aria-label={`Draft email: ${viewerState.processName}`}
    >
      <div
        ref={panelRef}
        tabIndex={-1}
        style={{
          width: '100%', maxWidth: '740px', maxHeight: '88vh',
          display: 'flex', flexDirection: 'column',
          background: 'var(--parchment)',
          border: '1px solid var(--rule-dark)',
          animation: 'artifact-panel-in 180ms cubic-bezier(0.22,1,0.36,1) both',
          outline: 'none',
        }}
      >
        {/* Chrome bar */}
        <div
          style={{
            background: 'var(--navy)',
            padding: '9px 16px',
            display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px',
            flexShrink: 0,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '10px', minWidth: 0, overflow: 'hidden' }}>
            <span
              className="font-sans font-bold"
              style={{ fontSize: '9px', letterSpacing: '0.16em', textTransform: 'uppercase', color: 'rgba(255,255,255,0.55)', flexShrink: 0 }}
            >
              Draft Email
            </span>
            <span
              className="font-mono"
              style={{ fontSize: '10px', color: 'rgba(255,255,255,0.4)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
              title={viewerState.processId}
            >
              {viewerState.processName}
            </span>
          </div>
          <button
            onClick={closeArtifact}
            style={{
              background: 'none', border: 'none', cursor: 'pointer',
              color: 'rgba(255,255,255,0.65)', display: 'flex', alignItems: 'center',
              padding: '3px', flexShrink: 0,
              transition: 'color 100ms',
            }}
            onMouseEnter={e => { (e.currentTarget as HTMLElement).style.color = '#fff' }}
            onMouseLeave={e => { (e.currentTarget as HTMLElement).style.color = 'rgba(255,255,255,0.65)' }}
            aria-label="Close"
          >
            <X size={13} strokeWidth={1.5} />
          </button>
        </div>

        {/* Scrollable body */}
        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column' }}>
          {loading && (
            <div style={{ padding: '40px', textAlign: 'center' }}>
              <span className="font-mono" style={{ fontSize: '11px', color: 'var(--muted)' }}>Loading…</span>
            </div>
          )}

          {fetchError && (
            <div style={{ padding: '24px' }}>
              <p className="font-mono" style={{ fontSize: '11px', color: 'var(--invalid-red)', margin: '0 0 4px' }}>
                Draft email could not be loaded.
              </p>
              <p className="font-mono" style={{ fontSize: '10px', color: 'var(--muted)', margin: 0 }}>
                {fetchError}
              </p>
            </div>
          )}

          {parsed && (
            <>
              {/* Metadata header */}
              <table style={{ width: '100%', borderCollapse: 'collapse', flexShrink: 0 }}>
                <tbody>
                  {META_KEYS.map(key => (
                    <tr key={key} style={{ borderBottom: '1px solid var(--rule)' }}>
                      <td
                        className="font-sans font-bold"
                        style={{
                          width: '68px', verticalAlign: 'top',
                          padding: '8px 12px 8px 20px',
                          fontSize: '9px', letterSpacing: '0.13em', textTransform: 'uppercase',
                          color: 'var(--muted)', whiteSpace: 'nowrap',
                        }}
                      >
                        {key}
                      </td>
                      <td
                        className="font-sans"
                        style={{
                          padding: '8px 20px 8px 0',
                          fontSize: '12px', color: 'var(--charcoal)', lineHeight: '1.5',
                          wordBreak: 'break-word',
                        }}
                      >
                        {metaValues[key]}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {/* Body */}
              <div
                style={{
                  padding: '20px 24px 36px',
                  borderTop: '2px solid var(--charcoal)',
                  flex: 1,
                }}
              >
                <ArtifactBody body={parsed.body} />
              </div>
            </>
          )}
        </div>
      </div>

    </div>
  )
}
