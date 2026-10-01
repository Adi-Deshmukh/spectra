import React, { useState } from 'react';
import Plot from 'react-plotly.js';
import type { FreqChartData, FreqCharacteristics } from '../types/signal';

interface Props {
  chartData?: FreqChartData;
  characteristics?: FreqCharacteristics;
}

export const FreqSpectrumChart: React.FC<Props> = ({ chartData, characteristics }) => {
  const [plotMode, setPlotMode] = useState<'psd' | 'fft'>('psd');

  const psdFreqs = Array.isArray(chartData?.psd_freqs) ? chartData.psd_freqs : [];
  const psdDb = Array.isArray(chartData?.psd_db) ? chartData.psd_db : [];
  const fftFreqs = Array.isArray(chartData?.fft_freqs) ? chartData.fft_freqs : [];
  const fftMagDb = Array.isArray(chartData?.fft_mag_db) ? chartData.fft_mag_db : [];

  const isPSD = plotMode === 'psd';
  const normalizedAxis = (characteristics?.frequency_units || '').toLowerCase() === 'cycles/sample';
  const rawX = isPSD ? psdFreqs : fftFreqs;
  const xVals = normalizedAxis ? rawX : rawX.map(f => f / 1000);
  const yVals = isPSD ? psdDb : fftMagDb;

  const hasData = xVals.length > 0 && yVals.length > 0;
  const chars = characteristics ?? {
    dominant_frequency_hz: 0,
    occupied_bandwidth_hz: 0,
    bandwidth_3db_hz: 0,
    spectral_centroid_hz: 0,
    spectral_bandwidth_hz: 0,
    spectral_flatness: 0,
    spectral_entropy: 0,
    frequency_label: 'Baseband',
    frequency_units: 'kHz',
  };

  return (
    <div className="glass-card flex flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-700/60 pb-2">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-cyan-400"></span>
          <h3 className="text-sm font-semibold text-slate-200 uppercase tracking-wider">
            Frequency Domain Analysis
          </h3>
          <span className="text-xs bg-cyan-950 text-cyan-400 border border-cyan-800 px-2 py-0.5 rounded">
            {chars.frequency_label || 'Baseband'}
          </span>
        </div>

        <div className="flex items-center gap-3 text-xs">
          <button
            onClick={() => setPlotMode('psd')}
            className={`px-2.5 py-1 rounded transition-colors ${
              isPSD ? 'bg-cyan-600 text-white font-medium' : 'bg-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            PSD (Welch)
          </button>
          <button
            onClick={() => setPlotMode('fft')}
            className={`px-2.5 py-1 rounded transition-colors ${
              !isPSD ? 'bg-cyan-600 text-white font-medium' : 'bg-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            FFT Spectrum
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs mb-1">
        <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
          <span className="text-slate-400 block">Occupied BW (99%)</span>
          <span className="text-cyan-300 font-semibold text-sm">
            {normalizedAxis ? (chars.occupied_bandwidth_hz ?? 0).toFixed(5) + ' cyc/sample' : ((chars.occupied_bandwidth_hz ?? 0) / 1000).toFixed(1) + ' kHz'}
          </span>
        </div>
        <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
          <span className="text-slate-400 block">Dominant Frequency</span>
          <span className="text-emerald-300 font-semibold text-sm">
            {normalizedAxis ? (chars.dominant_frequency_hz ?? 0).toFixed(5) + ' cyc/sample' : ((chars.dominant_frequency_hz ?? 0) / 1000).toFixed(1) + ' kHz'}
          </span>
        </div>
        <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
          <span className="text-slate-400 block">-3dB Bandwidth</span>
          <span className="text-amber-300 font-semibold text-sm">
            {normalizedAxis ? (chars.bandwidth_3db_hz ?? 0).toFixed(5) + ' cyc/sample' : ((chars.bandwidth_3db_hz ?? 0) / 1000).toFixed(1) + ' kHz'}
          </span>
        </div>
        <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
          <span className="text-slate-400 block">Spectral Flatness</span>
          <span className="text-purple-300 font-semibold text-sm">
            {(chars.spectral_flatness ?? 0).toFixed(3)}
          </span>
        </div>
      </div>

      {hasData ? (
        <Plot
          data={[
            {
              x: xVals,
              y: yVals,
              type: 'scatter',
              mode: 'lines',
              name: isPSD ? 'PSD (dB/Hz)' : 'FFT Mag (dB)',
              line: { color: '#0EA5E9', width: 1.5 },
            },
          ]}
          layout={{
            autosize: true,
            height: 240,
            margin: { l: 45, r: 20, t: 10, b: 35 },
            paper_bgcolor: 'transparent',
            plot_bgcolor: '#0B0F19',
            font: { color: '#94A3B8', size: 10 },
            xaxis: { title: normalizedAxis ? 'Normalized Frequency (cycles/sample)' : 'Baseband Frequency (kHz)', gridcolor: '#1E293B' },
            yaxis: { title: isPSD ? 'Power Density (dB/Hz)' : 'Magnitude (dB)', gridcolor: '#1E293B' },
          }}
          useResizeHandler
          className="w-full"
          config={{ responsive: true, displayModeBar: true }}
        />
      ) : (
        <div className="h-[240px] grid place-items-center text-xs text-amber-300 bg-slate-900/60 rounded p-4">
          No frequency spectrum data available.
        </div>
      )}
    </div>
  );
};
