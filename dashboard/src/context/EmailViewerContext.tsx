import { createContext, useContext, useState } from 'react'
import type { ReactNode } from 'react'

interface ViewerState {
  filePath: string
  verbatimQuote: string
  processName?: string
  citationIndex?: number
  citationTotal?: number
}

interface CitationContext {
  processName: string
  citationIndex: number
  citationTotal: number
}

interface EmailViewerContextType {
  viewerState: ViewerState | null
  openEmail: (filePath: string, verbatimQuote: string, context?: CitationContext) => void
  closeEmail: () => void
}

const EmailViewerContext = createContext<EmailViewerContextType | null>(null)

export function EmailViewerProvider({ children }: { children: ReactNode }) {
  const [viewerState, setViewerState] = useState<ViewerState | null>(null)

  return (
    <EmailViewerContext.Provider value={{
      viewerState,
      openEmail: (filePath, verbatimQuote, context) => setViewerState({ filePath, verbatimQuote, ...context }),
      closeEmail: () => setViewerState(null),
    }}>
      {children}
    </EmailViewerContext.Provider>
  )
}

export function useEmailViewer() {
  const ctx = useContext(EmailViewerContext)
  if (!ctx) throw new Error('useEmailViewer must be used inside EmailViewerProvider')
  return ctx
}
