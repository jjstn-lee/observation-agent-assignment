import { useEffect, useState } from 'react'
import type { Report, ValidationReport } from './types'
import { formatDollars, HOURLY_RATE } from '@/lib/utils'

import { TopBar } from './components/TopBar'
import { HeroStats } from './components/HeroStats'
import { ProcessTable } from './components/ProcessTable'
import { WeakSignals } from './components/WeakSignals'
import { ValidationBanner } from './components/ValidationBanner'
import { EmailViewerProvider } from './context/EmailViewerContext'
import { EmailViewer } from './components/EmailViewer'
import { ArtifactViewerProvider } from './context/ArtifactViewerContext'
import { ArtifactViewer } from './components/ArtifactViewer'

export default function App() {
  const [report, setReport] = useState<Report | null>(null)
  const [artifactIds, setArtifactIds] = useState<string[]>([])
  const [validation, setValidation] = useState<ValidationReport | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetch('/api/report')
      .then(r => { if (!r.ok) throw new Error(`report: HTTP ${r.status}`); return r.json() as Promise<Report> })
      .then(rep => setReport(rep))
      .catch(e => setError(String(e)))

    fetch('/api/artifacts')
      .then(r => r.ok ? r.json() as Promise<{ artifact_ids: string[] }> : { artifact_ids: [] })
      .then(data => setArtifactIds(data.artifact_ids))
      .catch(() => { /* artifacts are optional; fail silently */ })

    fetch('/api/validation')
      .then(r => r.ok ? r.json() as Promise<ValidationReport> : null)
      .then(data => { if (data) setValidation(data) })
      .catch(() => { /* validation is optional; fail silently */ })
  }, [])

  if (error) {
    return (
      <div style={{ padding: '48px 32px' }}>
        <p className="font-mono" style={{ fontSize: '13px', color: 'var(--invalid-red)', margin: '0 0 4px' }}>
          Dashboard data could not be loaded.
        </p>
        <p className="font-mono" style={{ fontSize: '10px', color: 'var(--muted)', margin: '0 0 8px' }}>
          {error}
        </p>
        <p className="font-sans" style={{ fontSize: '12px', color: 'var(--muted)', margin: 0 }}>
          Ensure the server is running and the analysis has completed.
        </p>
      </div>
    )
  }

  if (!report) {
    return (
      <div style={{ padding: '48px 32px' }}>
        <p className="font-mono" style={{ fontSize: '13px', color: 'var(--muted)' }}>Loading…</p>
      </div>
    )
  }

  return (
    <EmailViewerProvider>
      <ArtifactViewerProvider>
        <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', background: 'var(--parchment)' }}>
          <TopBar />

          <HeroStats
            totalHours={report.total_hours_per_month}
            totalDollars={report.total_dollars_per_month}
            processCount={report.process_count}
          />

          {validation && (
            <ValidationBanner
              validCitations={validation.valid_citations}
              totalCitations={validation.total_citations}
              invalidCitations={validation.invalid_citations}
            />
          )}

          <main style={{ flex: 1 }}>
            <ProcessTable
              processes={report.processes}
              artifactIds={artifactIds}
              batchCount={report.batch_count}
            />
            <WeakSignals signals={report.weak_signals} />
          </main>

          <footer>
            <div
              className="flex items-center justify-between px-8 py-3"
              style={{ borderTop: '1px solid var(--rule)' }}
            >
              <span className="font-sans" style={{ fontSize: '10px', color: 'var(--muted-light)' }}>
                Process Intelligence Dashboard · Enron Corp Email Archive Analysis
              </span>
              <span className="font-mono" style={{ fontSize: '10px', color: 'var(--muted-light)' }}>
                {report.total_hours_per_month.toFixed(1)} hrs/mo · {formatDollars(report.total_dollars_per_month)}/mo at ${HOURLY_RATE}/hr
              </span>
            </div>
          </footer>
        </div>

        <EmailViewer />
        <ArtifactViewer />
      </ArtifactViewerProvider>
    </EmailViewerProvider>
  )
}
