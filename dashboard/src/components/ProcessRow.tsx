import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import type { Process } from '@/types'
import { formatDollars } from '@/lib/utils'
import { MagnitudeBar } from './MagnitudeBar'
import { CitationItem } from './CitationItem'
import { useArtifactViewer } from '@/context/ArtifactViewerContext'

interface ProcessRowProps {
  process: Process
  rank: number
  maxHours: number
  maxDollars: number
  grid: string
  batchCount: number
  defaultExpanded?: boolean
  showExpandHint?: boolean
  hasArtifact?: boolean
}

const potentialColors: Record<string, { border: string; color: string }> = {
  high: { border: 'var(--navy)', color: 'var(--navy)' },
  medium: { border: 'var(--muted)', color: 'var(--muted)' },
  low: { border: 'var(--rule-dark)', color: 'var(--muted-light)' },
}

export function ProcessRow({ process, rank, maxHours, maxDollars, grid, batchCount, defaultExpanded = false, showExpandHint = false, hasArtifact = false }: ProcessRowProps) {
  const [expanded, setExpanded] = useState(defaultExpanded)
  const { openArtifact } = useArtifactViewer()
  const dollars = process.dollars_per_month
  const pot = potentialColors[process.automation_potential] ?? potentialColors.low
  const validCitations = process.citations.filter(c => c.citation_valid !== false)

  return (
    <>
      <button
        onClick={() => setExpanded(e => !e)}
        aria-expanded={expanded}
        style={{
          display: 'grid',
          gridTemplateColumns: grid,
          gap: '14px',
          padding: '10px 32px',
          borderBottom: '1px solid var(--rule)',
          background: expanded ? 'var(--footnote-bg)' : 'transparent',
          cursor: 'pointer',
          alignItems: 'start',
          transition: 'background 100ms',
          width: '100%',
          textAlign: 'left',
        }}
        onMouseEnter={e => { if (!expanded) (e.currentTarget as HTMLElement).style.background = 'var(--footnote-bg)' }}
        onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = expanded ? 'var(--footnote-bg)' : 'transparent' }}
      >
        {/* Rank + chevron */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '4px', paddingTop: '1px' }}>
          <span className="font-mono" style={{ color: 'var(--muted-light)', fontSize: '10px' }}>
            {String(rank).padStart(2, '0')}
          </span>
          <span style={{ color: 'var(--muted-light)', display: 'flex' }}>
            {expanded ? <ChevronDown size={11} /> : <ChevronRight size={11} />}
          </span>
        </div>

        {/* Name + description */}
        <div style={{ borderRight: '1px solid var(--rule)', paddingRight: '10px' }}>
          <div className="font-sans font-bold" style={{ fontSize: '13px', lineHeight: '1.3', color: 'var(--charcoal)' }}>
            {process.name}
          </div>
          <div className="font-sans" style={{ fontSize: '10px', color: 'var(--muted)', lineHeight: '1.5', marginTop: '2px' }}>
            {process.description}
          </div>
          {showExpandHint && !expanded && (
            <div
              className="font-sans"
              style={{ fontSize: '9px', color: 'var(--muted-light)', letterSpacing: '0.08em', marginTop: '5px' }}
            >
              click row to expand evidence ↓
            </div>
          )}
        </div>

        {/* Hrs/Mo */}
        <div>
          <div className="font-mono" style={{ fontSize: '13px', color: 'var(--muted)' }}>
            {process.hours_per_month.toFixed(1)}
          </div>
          <MagnitudeBar value={process.hours_per_month} max={maxHours} />
        </div>

        {/* $/Mo */}
        <div style={{ borderLeft: '1px solid rgba(30,58,95,0.15)', paddingLeft: '8px' }}>
          <div className="font-mono font-medium" style={{ fontSize: '13px', color: 'var(--navy-fg)' }}>
            {formatDollars(dollars)}
          </div>
          <MagnitudeBar value={dollars} max={maxDollars} />
        </div>

        {/* Freq */}
        <div className="font-sans" style={{ fontSize: '11px', color: 'var(--charcoal)', paddingTop: '1px' }}>
          {process.frequency.charAt(0).toUpperCase() + process.frequency.slice(1)}
        </div>

        {/* Corroboration */}
        <div>
          <span className="font-mono" style={{ fontSize: '12px', color: 'var(--muted)', fontFeatureSettings: '"tnum"' }}>
            {process.batch_sources.length}
          </span>
          <span className="font-mono" style={{ fontSize: '10px', color: 'var(--muted-light)', fontFeatureSettings: '"tnum"' }}>
            /{batchCount}
          </span>
        </div>

        {/* Automatable badge */}
        <div>
          <span
            className="font-sans font-bold"
            style={{
              fontSize: '9px',
              letterSpacing: '0.1em',
              padding: '2px 6px',
              border: `1px solid ${pot.border}`,
              color: pot.color,
              textTransform: 'uppercase',
              display: 'inline-block',
            }}
          >
            {process.automation_potential === 'high' ? 'YES' : process.automation_potential === 'medium' ? 'PARTIAL' : 'NO'}
          </span>
        </div>
      </button>

      {/* Expanded footnote — continues the table column grid */}
      {expanded && (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: grid,
            gap: '14px',
            padding: '12px 32px 16px',
            background: 'var(--footnote-bg)',
            borderTop: '1px solid var(--rule)',
            borderBottom: '1px solid var(--rule-dark)',
          }}
        >
          {/* Rank slot: empty */}
          <div />

          {/* Process slot: estimate + citations */}
          <div style={{ borderRight: '1px solid var(--rule)', paddingRight: '10px' }}>
            <p
              className="font-sans"
              style={{ fontSize: '10px', color: 'var(--muted)', marginBottom: '0', lineHeight: '1.6' }}
            >
              <span style={{ fontWeight: 600, color: 'var(--charcoal)', textTransform: 'uppercase', fontSize: '9px', letterSpacing: '0.1em' }}>
                Estimate:&nbsp;
              </span>
              {process.hours_reasoning}
            </p>

            <div
              className="font-sans font-bold"
              style={{
                fontSize: '9px',
                color: 'var(--muted)',
                letterSpacing: '0.12em',
                textTransform: 'uppercase',
                marginTop: '14px',
                paddingTop: '12px',
                borderTop: '1px solid var(--rule)',
                marginBottom: '10px',
              }}
            >
              {`Supporting Evidence — ${validCitations.length} source${validCitations.length !== 1 ? 's' : ''}`}
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0' }}>
              {validCitations.map((cit, i) => (
                <CitationItem key={i} citation={cit} index={i} processName={process.name} citationTotal={validCitations.length} />
              ))}
            </div>

            {hasArtifact && (
              <div
                style={{
                  marginTop: '14px',
                  paddingTop: '12px',
                  borderTop: '1px solid var(--rule)',
                }}
              >
                <div
                  className="font-sans font-bold"
                  style={{
                    fontSize: '9px',
                    color: 'var(--muted)',
                    letterSpacing: '0.12em',
                    textTransform: 'uppercase',
                    marginBottom: '8px',
                  }}
                >
                  Draft Email — 1 available
                </div>
                <button
                  onClick={e => { e.stopPropagation(); openArtifact(process.id, process.name) }}
                  className="font-sans font-bold"
                  style={{
                    fontSize: '9px',
                    letterSpacing: '0.12em',
                    textTransform: 'uppercase',
                    color: 'var(--charcoal)',
                    border: '1px solid var(--rule-dark)',
                    background: 'transparent',
                    padding: '4px 10px',
                    cursor: 'pointer',
                    transition: 'border-color 100ms, color 100ms',
                  }}
                  onMouseEnter={e => {
                    const el = e.currentTarget as HTMLElement
                    el.style.borderColor = 'var(--charcoal)'
                    el.style.color = 'var(--charcoal)'
                    el.style.background = 'var(--footnote-bg)'
                  }}
                  onMouseLeave={e => {
                    const el = e.currentTarget as HTMLElement
                    el.style.borderColor = 'var(--rule-dark)'
                    el.style.color = 'var(--charcoal)'
                    el.style.background = 'transparent'
                  }}
                >
                  View Draft Email →
                </button>
              </div>
            )}
          </div>
          {/* Remaining column slots: empty — grid carries the ruled structure through */}
        </div>
      )}
    </>
  )
}
