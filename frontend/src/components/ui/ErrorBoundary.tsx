import { Component, createElement } from 'react'
import type { ErrorInfo, ReactNode } from 'react'

interface Props {
  children: ReactNode
  fallback?: ReactNode
}

interface State {
  hasError: boolean
  error: Error | null
  retryKey: number
}

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false, error: null, retryKey: 0 }
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error, retryKey: 0 }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('ErrorBoundary caught:', error, info)
  }

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) return this.props.fallback
      return (
        <div className="flex flex-col items-center justify-center min-h-[40vh] text-gray-500">
          <div className="text-4xl mb-4">!</div>
          <h2 className="text-lg font-semibold text-gray-700 mb-2">Algo salió mal</h2>
          <p className="text-sm mb-4 max-w-md text-center">{this.state.error?.message}</p>
          <button
            onClick={() => this.setState((s) => ({ hasError: false, error: null, retryKey: s.retryKey + 1 }))}
            className="btn-primary text-sm"
          >
            Reintentar
          </button>
        </div>
      )
    }
    return createElement('div', { key: this.state.retryKey }, this.props.children)
  }
}
