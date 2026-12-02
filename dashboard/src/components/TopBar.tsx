import { Moon, Sun } from 'lucide-react'
import { useTheme } from '@/hooks/useTheme'

export function TopBar() {
  const { theme, toggle } = useTheme()

  return (
    <header
      style={{ background: 'var(--navy)' }}
      className="flex items-center justify-between px-8 py-3 shrink-0"
    >
      <div className="flex items-baseline gap-5">
        <span
          className="text-white font-sans font-bold tracking-widest"
          style={{ fontSize: '11px', letterSpacing: '0.16em' }}
        >
          PROCESS INTELLIGENCE DASHBOARD
        </span>
        <span
          className="font-sans tracking-wide"
          style={{ fontSize: '10px', color: 'rgba(255,255,255,0.5)', letterSpacing: '0.1em' }}
        >
          ENRON CORP
        </span>
      </div>

      <button
        onClick={toggle}
        aria-label={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
        style={{
          background: 'none',
          border: 'none',
          cursor: 'pointer',
          color: 'rgba(255,255,255,0.55)',
          display: 'flex',
          alignItems: 'center',
          padding: '3px',
          transition: 'color 100ms',
        }}
        onMouseEnter={e => { (e.currentTarget as HTMLElement).style.color = '#fff' }}
        onMouseLeave={e => { (e.currentTarget as HTMLElement).style.color = 'rgba(255,255,255,0.55)' }}
      >
        {theme === 'dark'
          ? <Sun size={13} strokeWidth={1.5} />
          : <Moon size={13} strokeWidth={1.5} />}
      </button>
    </header>
  )
}
