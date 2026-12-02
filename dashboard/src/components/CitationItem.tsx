import { ExternalLink } from 'lucide-react'
import type { Citation } from '@/types'
import { useEmailViewer } from '@/context/EmailViewerContext'

interface CitationItemProps {
  citation: Citation
  index: number
  processName?: string
  citationTotal?: number
}

function withEllipses(raw: string): string {
  const q = raw.trim()
  if (!q) return q
  const prefix = /^[a-z]/.test(q) ? '…' : ''
  const suffix = /[.!?…”’"']$/.test(q) ? '' : '…'
  return prefix + q + suffix
}

export function CitationItem({ citation, index, processName, citationTotal }: CitationItemProps) {
  const { openEmail } = useEmailViewer()
  const shortPath = citation.file_path.replace(/^corpus\//, '').replace(/\.$/, '').split('/').join(' › ')
  const quote = withEllipses(citation.verbatim_quote)

  return (
    <div
      style={{
        paddingLeft: '10px',
        paddingTop: index > 0 ? '10px' : '0',
        borderLeft: '2px solid var(--navy-fg)',
        borderTop: index > 0 ? '1px solid var(--rule)' : 'none',
      }}
    >
      <p
        className="font-sans"
        style={{
          fontSize: '11px',
          fontStyle: 'italic',
          color: 'var(--charcoal)',
          lineHeight: '1.6',
          margin: '0 0 3px',
        }}
      >
        &ldquo;{quote}&rdquo;
      </p>
      <div className="flex items-center gap-3">
        <a
          href={`/${citation.file_path}`}
          onClick={e => {
            e.preventDefault()
            openEmail(
              citation.file_path,
              citation.verbatim_quote,
              processName != null && citationTotal != null
                ? { processName, citationIndex: index, citationTotal }
                : undefined
            )
          }}
          className="font-sans hover:underline"
          title={citation.file_path}
          style={{
            fontSize: '10px',
            color: 'var(--navy-fg)',
            textDecoration: 'none',
            display: 'inline-flex',
            alignItems: 'center',
            gap: '3px',
            cursor: 'pointer',
          }}
        >
          {shortPath}
          <ExternalLink size={9} strokeWidth={1.5} />
        </a>
      </div>
      <p
        className="font-sans"
        style={{ fontSize: '10px', color: 'var(--muted)', marginTop: '2px', lineHeight: '1.4' }}
      >
        {citation.relevance}
      </p>
    </div>
  )
}
