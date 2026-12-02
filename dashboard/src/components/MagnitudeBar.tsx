interface MagnitudeBarProps {
  value: number
  max: number
}

export function MagnitudeBar({ value, max }: MagnitudeBarProps) {
  const pct = max > 0 ? Math.round((value / max) * 100) : 0
  return (
    <div
      style={{
        height: '3px',
        marginTop: '4px',
        background: 'var(--rule)',
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          height: '3px',
          width: `${pct}%`,
          background: 'var(--navy)',
        }}
      />
    </div>
  )
}
