import { formatDollars } from '@/lib/utils'

interface HeroStatsProps {
  totalHours: number
  totalDollars: number
  processCount: number
}

export function HeroStats({ totalHours, totalDollars, processCount }: HeroStatsProps) {
  return (
    <div
      className="hero-stats shrink-0"
      style={{ borderBottom: '1px solid var(--rule)' }}
    >
      <Stat
        label="Recoverable Hrs / Month"
        value={totalHours.toFixed(1)}
        sub={`${processCount} documented workflows`}
      />
      <Stat
        label="Monthly Value at $85 / hr"
        value={formatDollars(totalDollars)}
        sub="automation opportunity estimate"
        accent
      />
    </div>
  )
}

function Stat({ label, value, sub, accent }: { label: string; value: string; sub: string; accent?: boolean }) {
  return (
    <div className="hero-stat" style={{ borderRight: '1px solid var(--rule)' }}>
      <div
        className="font-sans tracking-widest uppercase"
        style={{ fontSize: '9px', color: 'var(--muted)', letterSpacing: '0.13em', marginBottom: '3px' }}
      >
        {label}
      </div>
      <div
        className="font-mono font-medium"
        style={{ fontSize: '28px', letterSpacing: '-0.02em', color: accent ? 'var(--navy-fg)' : 'var(--charcoal)' }}
      >
        {value}
      </div>
      <div
        className="font-mono"
        style={{ fontSize: '10px', color: 'var(--muted-light)', marginTop: '2px' }}
      >
        {sub}
      </div>
    </div>
  )
}
