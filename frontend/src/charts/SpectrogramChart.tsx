import React from 'react';
import Plot from 'react-plotly.js';
import type { SpectrogramData } from '../types/signal';

interface Props {
  data?: SpectrogramData;
}

export const SpectrogramChart: React.FC<Props> = ({ data }) => {
  const timeArr = Array.isArray(data?.time) ? data.time : [];
  const freqArr = Array.isArray(data?.freq) ? data.freq : [];
  const zDbArr = Array.isArray(data?.z_db) ? data.z_db : [];
  const freqKHz = freqArr.map(f => f / 1000);

  const hasData = timeArr.length > 0 && freqArr.length > 0 && zDbArr.length > 0;
  const params = data?.params ?? { nfft: 256, nperseg: 256, noverlap: 128, window: 'hann' };

  return (
    <div className="glass-card flex flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-700/60 pb-2">
        <h3 className="text-sm font-semibold text-slate-200 uppercase tracking-wider flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-cyan-400"></span> STFT Spectrogram Heatmap
        </h3>
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <span className="bg-slate-900 border border-slate-800 px-2 py-0.5 rounded">
            NFFT: {params.nfft}
          </span>
          <span className="bg-slate-900 border border-slate-800 px-2 py-0.5 rounded">
            Window: {params.nperseg} (Overlap: {params.noverlap})
          </span>
        </div>
      </div>

      {hasData ? (
        <Plot
          data={[
            {
              x: timeArr,
              y: freqKHz,
              z: zDbArr,
              type: 'heatmap',
              colorscale: 'Viridis',
              colorbar: {
                title: 'Magnitude (dB)',
                titleside: 'right',
                tickfont: { color: '#94A3B8', size: 9 },
                titlefont: { color: '#94A3B8', size: 10 },
              },
            },
          ]}
          layout={{
            autosize: true,
            height: 280,
            margin: { l: 45, r: 60, t: 10, b: 35 },
            paper_bgcolor: 'transparent',
            plot_bgcolor: '#0B0F19',
            font: { color: '#94A3B8', size: 10 },
            xaxis: { title: 'Time (seconds)', gridcolor: '#1E293B' },
            yaxis: { title: 'Frequency (kHz)', gridcolor: '#1E293B' },
          }}
          useResizeHandler
          className="w-full"
          config={{ responsive: true, displayModeBar: true }}
        />
      ) : (
        <div className="h-[280px] grid place-items-center text-xs text-amber-300 bg-slate-900/60 rounded p-4">
          No spectrogram data available.
        </div>
      )}
    </div>
  );
};
