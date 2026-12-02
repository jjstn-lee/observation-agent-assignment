interface ValidationBannerProps {
  validCitations: number
  totalCitations: number
  invalidCitations: number
}

export function ValidationBanner({ validCitations, totalCitations, invalidCitations }: ValidationBannerProps) {
  const passRate = (validCitations / totalCitations * 100).toFixed(1)

  return (
    <div
      className="flex items-center gap-6 px-8 py-3"
      style={{ borderBottom: '1px solid var(--rule)' }}
    >
      <span
        className="font-sans font-bold tracking-widest uppercase"
        style={{ fontSize: '9px', letterSpacing: '0.14em', color: 'var(--muted)' }}
      >
        Citation Validation
      </span>
      <span className="font-mono" style={{ fontSize: '12px', color: 'var(--valid-green)', fontWeight: 500 }}>
        {validCitations} verified
      </span>
      {invalidCitations > 0 && (
        <span className="font-mono" style={{ fontSize: '12px', color: 'var(--invalid-red)', fontWeight: 500 }}>
          {invalidCitations} unverified
        </span>
      )}
      <span className="font-mono" style={{ fontSize: '12px', color: 'var(--charcoal)', fontWeight: 500 }}>
        {passRate}% pass rate
      </span>
      <span className="font-sans" style={{ fontSize: '10px', color: 'var(--muted-light)' }}>
        Fuzzy-matched at ≥90% similarity · step-1 sliding window · whitespace-normalized
      </span>
    </div>
  )
}
