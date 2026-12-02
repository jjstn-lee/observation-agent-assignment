import type { Process } from '@/types'
import { ProcessRow } from './ProcessRow'

interface ProcessTableProps {
  processes: Process[]
  artifactIds: string[]
}

const GRID = '36px minmax(220px,1fr) 88px 96px 68px 68px'

const TH_STYLE: React.CSSProperties = {
  fontSize: '9px',
  letterSpacing: '0.13em',
  textTransform: 'uppercase' as const,
  fontVariantCaps: 'small-caps',
  color: 'var(--muted)',
  fontWeight: 600,
}

export function ProcessTable({ processes: procs, artifactIds, batchCount }: ProcessTableProps) {
  const maxHours = Math.max(...procs.map(p => p.hours_per_month))
  const maxDollars = Math.max(...procs.map(p => p.dollars_per_month))

  return (
    <section>
      {/* Horizontal scroll wrapper for narrow viewports */}
      <div style={{ overflowX: 'auto', WebkitOverflowScrolling: 'touch' }}>
        <div style={{ minWidth: '760px' }}>
          {/* Column headers */}
          <div
            className="font-sans"
            style={{
              display: 'grid',
              gridTemplateColumns: GRID,
              gap: '14px',
              padding: '12px 32px 8px',
              borderBottom: '2px solid var(--charcoal)',
            }}
          >
            <div style={TH_STYLE}>#</div>
            <div style={{ ...TH_STYLE, borderRight: '1px solid var(--rule-dark)', paddingRight: '10px' }}>Process &amp; Description</div>
            <div style={TH_STYLE}>Hrs / Mo</div>
            <div style={TH_STYLE}>$ / Mo</div>
            <div style={TH_STYLE}>Frequency</div>
            <div>
              <div style={TH_STYLE} title={`Number of analysis batches (out of ${batchCount}) that independently identified this process. Higher = stronger evidence.`} aria-label={`Corroboration: how many of the ${batchCount} analysis batches independently identified this process`}>Corroboration</div>
              <div className="font-mono" style={{ fontSize: '8px', color: 'var(--muted-light)', marginTop: '2px', letterSpacing: '0.03em' }}>of {batchCount}</div>
            </div>
            <div style={TH_STYLE}>Potential</div>
          </div>

          {/* Rows */}
          <div>
            {procs.map((proc, i) => (
              <ProcessRow
                key={proc.id}
                process={proc}
                rank={i + 1}
                maxHours={maxHours}
                maxDollars={maxDollars}
                grid={GRID}
                batchCount={batchCount}
                showExpandHint={i < 3}
                hasArtifact={artifactIds.includes(proc.id)}
              />
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
