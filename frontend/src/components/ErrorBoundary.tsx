import React, { Component, ErrorInfo, ReactNode } from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

interface Props {
  children: ReactNode;
  fallbackTitle?: string;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('SPECTRA UI Error Boundary caught an error:', error, errorInfo);
  }

  public handleReset = () => {
    this.setState({ hasError: false, error: null });
  };

  public render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-[280px] w-full rounded-2xl bg-black/60 border border-amber-500/30 p-8 flex flex-col items-center justify-center text-center space-y-4 shadow-xl backdrop-blur-md my-4">
          <div className="h-12 w-12 rounded-full bg-amber-500/10 border border-amber-500/30 flex items-center justify-center text-amber-400">
            <AlertTriangle className="h-6 w-6" />
          </div>
          <div className="space-y-1 max-w-md">
            <h3 className="text-base font-bold text-white font-mono">
              {this.props.fallbackTitle || 'SPECTRA View Encountered a Render Issue'}
            </h3>
            <p className="text-xs text-white/60 leading-relaxed">
              An unexpected error occurred while rendering this component. The rest of the platform remains active.
            </p>
            {this.state.error?.message && (
              <p className="text-[11px] font-mono text-amber-300/80 bg-amber-950/40 border border-amber-800/40 px-3 py-1.5 rounded-lg mt-2 inline-block">
                {this.state.error.message}
              </p>
            )}
          </div>
          <button
            onClick={this.handleReset}
            className="bg-white/10 hover:bg-white/20 text-white border border-white/25 px-4 py-2 rounded-full text-xs font-semibold flex items-center gap-2 transition-all hover:scale-105"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Retry View
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}
