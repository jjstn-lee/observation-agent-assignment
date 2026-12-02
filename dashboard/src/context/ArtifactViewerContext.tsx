import { createContext, useContext, useState } from 'react'
import type { ReactNode } from 'react'

interface ArtifactViewerState {
  processId: string
  processName: string
}

interface ArtifactViewerContextType {
  viewerState: ArtifactViewerState | null
  openArtifact: (processId: string, processName: string) => void
  closeArtifact: () => void
}

const ArtifactViewerContext = createContext<ArtifactViewerContextType | null>(null)

export function ArtifactViewerProvider({ children }: { children: ReactNode }) {
  const [viewerState, setViewerState] = useState<ArtifactViewerState | null>(null)

  return (
    <ArtifactViewerContext.Provider value={{
      viewerState,
      openArtifact: (processId, processName) => setViewerState({ processId, processName }),
      closeArtifact: () => setViewerState(null),
    }}>
      {children}
    </ArtifactViewerContext.Provider>
  )
}

export function useArtifactViewer() {
  const ctx = useContext(ArtifactViewerContext)
  if (!ctx) throw new Error('useArtifactViewer must be inside ArtifactViewerProvider')
  return ctx
}
