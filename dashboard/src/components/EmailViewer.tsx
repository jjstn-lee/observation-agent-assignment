import { useEffect, useRef, useState } from 'react'
import { X } from 'lucide-react'
import { useEmailViewer } from '@/context/EmailViewerContext'

interface ParsedEmail {
  headers: Record<string, string>
  body: string
}

function parseEmail(raw: string): ParsedEmail {
  const blankLine = raw.indexOf('\n\n')
  if (blankLine === -1) return { headers: {}, body: raw }

  const headerSection = raw.slice(0, blankLine)
  const body = raw.slice(blankLine + 2)

  const headers: Record<string, string> = {}
  let currentKey = ''
  for (const line of headerSection.split('\n')) {
    if (/^\s/.test(line) && currentKey) {
      headers[currentKey] = (headers[currentKey] ?? '') + ' ' + line.trim()
    } else {
      const colonIdx = line.indexOf(':')
      if (colonIdx > 0) {
        currentKey = line.slice(0, colonIdx).toLowerCase().trim()
        headers[currentKey] = line.slice(colonIdx + 1).trim()
      }
    }
  }

  return { headers, body }
}

function formatDate(dateStr: string): string {
  try {
    const d = new Date(dateStr)
    if (isNaN(d.getTime())) return dateStr
    return d.toLocaleString('en-US', {
      weekday: 'long', year: 'numeric', month: 'long', day: 'numeric',
      hour: '2-digit', minute: '2-digit',
    })
  } catch {
    return dateStr
  }
}

// Strip angle brackets from addresses like "<foo@bar.com>"
function cleanAddress(addr: string): string {
  return addr.replace(/<([^>]+)>/g, '$1').trim()
}

interface BodyProps {
  body: string
  quote: string
}

function EmailBody({ body, quote }: BodyProps) {
  const highlightRef = useRef<HTMLSpanElement>(null)

  useEffect(() => {
    const el = highlightRef.current
    if (!el) return
    // Delay so the container has painted before we scroll
    const id = setTimeout(() => el.scrollIntoView({ behavior: 'smooth', block: 'center' }), 80)
    return () => clearTimeout(id)
  }, [body, quote])

  const trimmedQuote = quote.trim()
  const idx = body.toLowerCase().indexOf(trimmedQuote.toLowerCase())

  if (idx !== -1) {
    const before = body.slice(0, idx)
    const matched = body.slice(idx, idx + trimmedQuote.length)
    const after = body.slice(idx + trimmedQuote.length)

    return (
      <pre style={bodyStyle}>
        {before}
        <span
          ref={highlightRef}
          style={{
            background: 'var(--footnote-bg)',
            borderLeft: '2px solid var(--navy-fg)',
            paddingLeft: '7px',
            marginLeft: '-9px',
            display: 'inline',
          }}
        >{matched}</span>
        {after}
      </pre>
    )
  }

  // Quote not found verbatim — show full body, cited passage below
  return (
    <>
      <pre style={bodyStyle}>{body}</pre>
      <div style={{
        marginTop: '24px',
        borderTop: '1px solid var(--rule)',
        paddingTop: '16px',
      }}>
        <div
          className="font-sans font-bold"
          style={{ fontSize: '9px', letterSpacing: '0.13em', textTransform: 'uppercase', color: 'var(--muted)', marginBottom: '6px' }}
        >
          Cited passage
        </div>
        <div style={{ paddingLeft: '10px', borderLeft: '2px solid var(--navy-fg)' }}>
          <p className="font-sans" style={{ fontSize: '12px', fontStyle: 'italic', color: 'var(--charcoal)', margin: 0, lineHeight: '1.65' }}>
            &ldquo;{trimmedQuote}&rdquo;
          </p>
        </div>
      </div>
    </>
  )
}

const bodyStyle: React.CSSProperties = {
  fontFamily: "'IBM Plex Sans Condensed', ui-sans-serif, sans-serif",
  fontSize: '12px',
  lineHeight: '1.75',
  color: 'var(--charcoal)',
  margin: 0,
  padding: 0,
  whiteSpace: 'pre-wrap',
  wordBreak: 'break-word',
}

const META_ROWS = ['from', 'to', 'subject', 'date'] as const

export function EmailViewer() {
  const { viewerState, closeEmail } = useEmailViewer()
  const [rawEmail, setRawEmail] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [fetchError, setFetchError] = useState<string | null>(null)
  const panelRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!viewerState) {
      setRawEmail(null)
      return
    }
    setLoading(true)
    setFetchError(null)
    setRawEmail(null)
    fetch(`/${viewerState.filePath}`)
      .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.text() })
      .then(text => setRawEmail(text))
      .catch(e => setFetchError(String(e)))
      .finally(() => setLoading(false))
  }, [viewerState?.filePath])

  useEffect(() => {
    document.body.style.overflow = viewerState ? 'hidden' : ''
    return () => { document.body.style.overflow = '' }
  }, [viewerState])

  useEffect(() => {
    if (!viewerState) return
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') closeEmail() }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [viewerState, closeEmail])

  useEffect(() => {
    if (!viewerState) return
    const id = setTimeout(() => panelRef.current?.focus(), 20)
    return () => clearTimeout(id)
  }, [viewerState])

  if (!viewerState) return null

  const parsed = rawEmail ? parseEmail(rawEmail) : null

  const displayFrom = cleanAddress(parsed?.headers['x-from'] || parsed?.headers['from'] || '—')
  const displayTo = cleanAddress(parsed?.headers['x-to'] || parsed?.headers['to'] || '—')
  const subject = parsed?.headers['subject'] || '(no subject)'
  const date = parsed?.headers['date'] ? formatDate(parsed.headers['date']) : '—'

  const metaValues: Record<typeof META_ROWS[number], string> = {
    from: displayFrom,
    to: displayTo,
    subject,
    date,
  }

  const shortPath = viewerState.filePath.replace(/^corpus\//, '')

  return (
    <div
      style={{
        position: 'fixed', inset: 0, zIndex: 1000,
        background: 'rgba(8, 18, 32, 0.74)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        padding: '32px 24px',
        animation: 'email-backdrop-in 140ms ease-out both',
      }}
      onClick={e => { if (e.target === e.currentTarget) closeEmail() }}
      role="dialog"
      aria-modal="true"
      aria-label={`Email record: ${subject}`}
    >
      <div
        ref={panelRef}
        tabIndex={-1}
        style={{
          width: '100%', maxWidth: '740px', maxHeight: '88vh',
          display: 'flex', flexDirection: 'column',
          background: 'var(--parchment)',
          border: '1px solid var(--rule-dark)',
          animation: 'email-panel-in 180ms cubic-bezier(0.22,1,0.36,1) both',
          outline: 'none',
        }}
      >
        {/* Chrome bar */}
        <div
          style={{
            background: 'var(--navy)',
            padding: '9px 16px',
            flexShrink: 0,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
            <div style={{ display: 'flex', alignItems: 'baseline', gap: '10px', minWidth: 0, overflow: 'hidden' }}>
              <span
                className="font-sans font-bold"
                style={{ fontSize: '9px', letterSpacing: '0.16em', textTransform: 'uppercase', color: 'rgba(255,255,255,0.55)', flexShrink: 0 }}
              >
                Email Record
              </span>
              <span
                className="font-mono"
                style={{ fontSize: '10px', color: 'rgba(255,255,255,0.4)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
                title={viewerState.filePath}
              >
                {shortPath}
              </span>
            </div>
            <button
              onClick={closeEmail}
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
          {viewerState.processName && (
            <div style={{ marginTop: '3px' }}>
              <span
                className="font-sans"
                style={{ fontSize: '9px', color: 'rgba(255,255,255,0.4)', letterSpacing: '0.06em' }}
              >
                Re: {viewerState.processName}
                {viewerState.citationTotal != null && viewerState.citationIndex != null
                  ? ` · Citation ${viewerState.citationIndex + 1} of ${viewerState.citationTotal}`
                  : ''}
              </span>
            </div>
          )}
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
                Email file could not be loaded.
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
                  {META_ROWS.map(key => (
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
                        className="font-mono"
                        style={{
                          padding: '8px 20px 8px 0',
                          fontSize: '11px', color: 'var(--charcoal)', lineHeight: '1.5',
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
                <EmailBody body={parsed.body} quote={viewerState.verbatimQuote} />
              </div>
            </>
          )}
        </div>
      </div>

    </div>
  )
}
