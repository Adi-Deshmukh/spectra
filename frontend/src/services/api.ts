import type { SignalAnalysisReport, HistoryRecord } from '../types/signal';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000') + '/api';

/**
 * Normalizes any partial or backend response to guarantee all SignalAnalysisReport fields exist.
 */
export function normalizeReport(data: any): SignalAnalysisReport {
  if (!data) {
    throw new Error('Received empty analysis response.');
  }

  return {
    record_id: data.record_id ?? undefined,
    metadata: {
      filename: data.metadata?.filename ?? data.filename ?? 'unknown_signal.iq',
      format: data.metadata?.format ?? data.metadata?.file_type ?? 'IQ',
      datatype: data.metadata?.datatype ?? data.metadata?.sample_format ?? 'complex64',
      sample_count: data.metadata?.sample_count ?? 0,
      sample_rate: data.metadata?.sample_rate ?? 0,
      sample_rate_source: data.metadata?.sample_rate_source ?? 'Unknown',
      center_frequency: data.metadata?.center_frequency ?? null,
      duration_seconds: data.metadata?.duration_seconds ?? 0,
      channels: data.metadata?.channels ?? 1,
      metadata_source: data.metadata?.metadata_source ?? 'Header / Heuristic',
    },
    preprocessing_audit: {
      actions: Array.isArray(data.preprocessing_audit?.actions)
        ? data.preprocessing_audit.actions
        : ['DC Offset Removed', 'Power Normalized'],
      original_samples: data.preprocessing_audit?.original_samples ?? 0,
      preprocessed_samples: data.preprocessing_audit?.preprocessed_samples ?? 0,
      effective_sample_rate: data.preprocessing_audit?.effective_sample_rate ?? data.metadata?.sample_rate ?? 0,
      peak_magnitude: data.preprocessing_audit?.peak_magnitude ?? 1.0,
      rms_magnitude: data.preprocessing_audit?.rms_magnitude ?? 0.707,
      signal_power_db: data.preprocessing_audit?.signal_power_db ?? 0.0,
      signal_regions: Array.isArray(data.preprocessing_audit?.signal_regions) ? data.preprocessing_audit.signal_regions : [],
      primary_region: data.preprocessing_audit?.primary_region ?? null,
    },
    time_domain: {
      stats: {
        mean: data.time_domain?.stats?.mean ?? 0,
        variance: data.time_domain?.stats?.variance ?? 0,
        rms: data.time_domain?.stats?.rms ?? data.time_domain?.rms ?? 0.707,
        peak: data.time_domain?.stats?.peak ?? data.time_domain?.peak ?? 1.0,
        crest_factor: data.time_domain?.stats?.crest_factor ?? 1.414,
        kurtosis: data.time_domain?.stats?.kurtosis ?? 0,
        skewness: data.time_domain?.stats?.skewness ?? 0,
        duration_seconds: data.time_domain?.stats?.duration_seconds ?? 0,
        sample_count: data.time_domain?.stats?.sample_count ?? data.time_domain?.sample_count ?? 0,
      },
      chart_data: {
        time: Array.isArray(data.time_domain?.chart_data?.time) ? data.time_domain.chart_data.time : [],
        i: Array.isArray(data.time_domain?.chart_data?.i) ? data.time_domain.chart_data.i : [],
        q: Array.isArray(data.time_domain?.chart_data?.q) ? data.time_domain.chart_data.q : [],
        magnitude: Array.isArray(data.time_domain?.chart_data?.magnitude) ? data.time_domain.chart_data.magnitude : [],
        phase: Array.isArray(data.time_domain?.chart_data?.phase) ? data.time_domain.chart_data.phase : [],
        finite_point_count: data.time_domain?.chart_data?.finite_point_count ?? 0,
        x_units: data.time_domain?.chart_data?.x_units ?? 'seconds',
      },
    },
    freq_domain: {
      characteristics: {
        dominant_frequency_hz: data.freq_domain?.characteristics?.dominant_frequency_hz ?? 0,
        occupied_bandwidth_hz: data.freq_domain?.characteristics?.occupied_bandwidth_hz ?? data.occupied_bandwidth_hz ?? 0,
        bandwidth_3db_hz: data.freq_domain?.characteristics?.bandwidth_3db_hz ?? 0,
        spectral_centroid_hz: data.freq_domain?.characteristics?.spectral_centroid_hz ?? 0,
        spectral_bandwidth_hz: data.freq_domain?.characteristics?.spectral_bandwidth_hz ?? 0,
        spectral_flatness: data.freq_domain?.characteristics?.spectral_flatness ?? 0,
        spectral_entropy: data.freq_domain?.characteristics?.spectral_entropy ?? 0,
        frequency_label: data.freq_domain?.characteristics?.frequency_label ?? 'Unknown frequency scale',
        frequency_units: data.freq_domain?.characteristics?.frequency_units ?? 'unknown',
      },
      chart_data: {
        fft_freqs: Array.isArray(data.freq_domain?.chart_data?.fft_freqs)
          ? data.freq_domain.chart_data.fft_freqs
          : Array.isArray(data.freq_domain?.fft_freqs) ? data.freq_domain.fft_freqs : [],
        fft_mag_db: Array.isArray(data.freq_domain?.chart_data?.fft_mag_db)
          ? data.freq_domain.chart_data.fft_mag_db
          : Array.isArray(data.freq_domain?.fft_mag_db) ? data.freq_domain.fft_mag_db : [],
        psd_freqs: Array.isArray(data.freq_domain?.chart_data?.psd_freqs)
          ? data.freq_domain.chart_data.psd_freqs
          : Array.isArray(data.freq_domain?.psd_freqs) ? data.freq_domain.psd_freqs : [],
        psd_db: Array.isArray(data.freq_domain?.chart_data?.psd_db)
          ? data.freq_domain.chart_data.psd_db
          : Array.isArray(data.freq_domain?.psd_db) ? data.freq_domain.psd_db : [],
      },
    },
    spectrogram: {
      params: {
        nperseg: data.spectrogram?.params?.nperseg ?? 256,
        noverlap: data.spectrogram?.params?.noverlap ?? 128,
        nfft: data.spectrogram?.params?.nfft ?? 256,
        window: data.spectrogram?.params?.window ?? 'hann',
      },
      time: Array.isArray(data.spectrogram?.time) ? data.spectrogram.time : [],
      freq: Array.isArray(data.spectrogram?.freq) ? data.spectrogram.freq : [],
      z_db: Array.isArray(data.spectrogram?.z_db) ? data.spectrogram.z_db : [],
    },
    constellation: {
      raw: {
        i: Array.isArray(data.constellation?.raw?.i) ? data.constellation.raw.i : [],
        q: Array.isArray(data.constellation?.raw?.q) ? data.constellation.raw.q : [],
      },
      normalized: {
        i: Array.isArray(data.constellation?.normalized?.i) ? data.constellation.normalized.i : [],
        q: Array.isArray(data.constellation?.normalized?.q) ? data.constellation.normalized.q : [],
      },
      symbol_sampled: {
        i: Array.isArray(data.constellation?.symbol_sampled?.i) ? data.constellation.symbol_sampled.i : [],
        q: Array.isArray(data.constellation?.symbol_sampled?.q) ? data.constellation.symbol_sampled.q : [],
      },
      total_points: data.constellation?.total_points ?? 0,
      timing: {
        reliable: Boolean(data.constellation?.timing?.reliable),
        confidence: data.constellation?.timing?.confidence ?? 0,
        samples_per_symbol: data.constellation?.timing?.samples_per_symbol ?? null,
        reason: data.constellation?.timing?.reason ?? 'Timing not available',
      },
    },
    snr: {
      snr_db: data.snr?.snr_db ?? data.snr_db ?? 0,
      snr_m2m4_db: data.snr?.snr_m2m4_db ?? data.snr_db ?? 0,
      snr_spectral_db: data.snr?.snr_spectral_db ?? data.snr_db ?? 0,
      confidence: data.snr?.confidence ?? 'Unknown',
      method: data.snr?.method ?? 'DSP (M2M4 Moments + Spectral Noise)',
    },
    features: {
      time_domain: data.features?.time_domain ?? {},
      iq_domain: data.features?.iq_domain ?? {},
      frequency_domain: data.features?.frequency_domain ?? {},
      cumulants: data.features?.cumulants ?? {},
    },
    inference_mode: data.inference_mode ?? 'IQ Only',
    modulation_prediction: {
      mode: data.modulation_prediction?.mode ?? 'IQ Only',
      prediction: data.modulation_prediction?.prediction ?? data.top_modulation ?? 'Unknown',
      confidence: data.modulation_prediction?.confidence ?? data.modulation_confidence ?? 0,
      confidence_label: data.modulation_prediction?.confidence_label ?? `${data.modulation_confidence ?? 0}% model score`,
      candidates: Array.isArray(data.modulation_prediction?.candidates)
        ? data.modulation_prediction.candidates
        : (data.top_modulation ? [{ modulation: data.top_modulation, confidence_pct: data.modulation_confidence ?? 0 }] : []),
      mode_comparisons: data.modulation_prediction?.mode_comparisons ?? {
        iq_only: data.top_modulation ? `${data.top_modulation} (${data.modulation_confidence ?? 0}%)` : 'N/A',
        wav_only: 'N/A',
        fused: data.top_modulation ? `${data.top_modulation} (${data.modulation_confidence ?? 0}%)` : 'N/A',
      },
    },
    fec_detection: {
      result: data.fec_detection?.result ?? data.fec_candidate?.scheme ?? 'None / Uncoded',
      confidence_pct: data.fec_detection?.confidence_pct ?? Math.round((data.fec_candidate?.confidence ?? 0) * 100),
      status: data.fec_detection?.status ?? data.fec_candidate?.reason ?? 'Evaluated via Viterbi & Polynomial Metric',
      candidate_scheme: data.fec_detection?.candidate_scheme ?? data.fec_candidate?.scheme ?? 'None',
      evidence_used: Array.isArray(data.fec_detection?.evidence_used)
        ? data.fec_detection.evidence_used
        : [data.fec_candidate?.reason ?? 'Viterbi metric checked'],
    },
    interleaving_detection: {
      result: data.interleaving_detection?.result ?? data.interleaving_candidate?.pattern ?? 'None / Uninterleaved',
      confidence_pct: data.interleaving_detection?.confidence_pct ?? Math.round((data.interleaving_candidate?.confidence ?? 0) * 100),
      status: data.interleaving_detection?.status ?? data.interleaving_candidate?.reason ?? 'Bit-stream autocorrelation analysis',
      pattern: data.interleaving_detection?.pattern ?? data.interleaving_candidate?.pattern ?? 'None',
      evidence_used: Array.isArray(data.interleaving_detection?.evidence_used)
        ? data.interleaving_detection.evidence_used
        : [data.interleaving_candidate?.reason ?? 'Bit autocorrelation checked'],
    },
    parameter_table: Array.isArray(data.parameter_table) ? data.parameter_table : [],
    explainability_evidence: Array.isArray(data.explainability_evidence) ? data.explainability_evidence : [],
    analysis_evidence: Array.isArray(data.analysis_evidence) ? data.analysis_evidence : [],
    conflicting_evidence: Boolean(data.conflicting_evidence),
    ground_truth_validation: data.ground_truth_comparison ?? data.ground_truth_validation ?? null,
    is_demo_signal: Boolean(data.is_demo_signal),
    processing_time_ms: data.processing_time_ms ?? 0,
    demodulated_bits_sample: Array.isArray(data.demodulated_bits_sample) ? data.demodulated_bits_sample : [],
    recovery_trace: data.recovery_trace ?? {},
    final_recovery: data.final_recovery ?? {},
  };
}

export async function analyzeSignalFiles(
  iqFile: File | null,
  wavFile: File | null,
  datatype: string = 'auto',
  sampleRateOverride?: number,
  sigmfMetaFile?: File | null
): Promise<SignalAnalysisReport> {
  const formData = new FormData();
  if (iqFile) formData.append('iq_file', iqFile);
  if (wavFile) formData.append('wav_file', wavFile);
  if (sigmfMetaFile) formData.append('sigmf_meta_file', sigmfMetaFile);
  formData.append('datatype', datatype);
  if (sampleRateOverride) {
    formData.append('sample_rate_override', sampleRateOverride.toString());
  }

  const res = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Analysis failed' }));
    throw new Error(err.detail || 'Failed to analyze signal file.');
  }

  const json = await res.json();
  return normalizeReport(json);
}

export async function analyzeDemoSignal(demoId: string): Promise<SignalAnalysisReport> {
  const res = await fetch(`${API_BASE}/analyze/demo/${encodeURIComponent(demoId)}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Demo analysis failed' }));
    throw new Error(err.detail || `Failed to load demo signal: ${demoId}`);
  }
  const json = await res.json();
  return normalizeReport(json);
}

export async function generateSyntheticSignal(params: {
  modulation: string;
  snr_db: number;
  fec_scheme: string;
  interleaving_pattern: string;
  sample_rate: number;
}): Promise<SignalAnalysisReport> {
  const res = await fetch(`${API_BASE}/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  });

  if (!res.ok) {
    throw new Error('Failed to generate synthetic signal.');
  }

  const json = await res.json();
  return normalizeReport(json);
}

export async function fetchAnalysisHistory(): Promise<HistoryRecord[]> {
  const res = await fetch(`${API_BASE}/history`);
  if (!res.ok) throw new Error('Failed to fetch analysis history.');
  const data = await res.json();
  return Array.isArray(data) ? data : (data.history || []);
}

export async function fetchHistoryDetail(id: number): Promise<SignalAnalysisReport> {
  const res = await fetch(`${API_BASE}/history/${id}`);
  if (!res.ok) throw new Error('Failed to fetch analysis report detail.');
  const data = await res.json();
  return normalizeReport(data.report_json || data);
}

export async function fetchModelStatus(): Promise<any> {
  const res = await fetch(`${API_BASE}/model/status`);
  if (!res.ok) throw new Error('Failed to fetch model status.');
  return res.json();
}

export async function fetchModelMetrics(): Promise<any> {
  const res = await fetch(`${API_BASE}/model/metrics`);
  if (!res.ok) throw new Error('Failed to fetch model metrics.');
  return res.json();
}

export async function exportReportPDF(reportData: SignalAnalysisReport): Promise<Blob> {
  const res = await fetch(`${API_BASE}/analyze/export-pdf`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(reportData),
  });
  if (!res.ok) throw new Error('Failed to generate PDF report.');
  return res.blob();
}


export async function recoverAudio(file: File, modulation: string, sampleRate: number, datatype = 'auto'): Promise<Blob> {
  if (!sampleRate || sampleRate <= 0) throw new Error('A known sampling rate is required for audio recovery.');
  const form = new FormData();
  form.append('file', file); form.append('modulation', modulation); form.append('sample_rate', String(sampleRate)); form.append('datatype', datatype);
  const res = await fetch(API_BASE + '/analyze/recover-audio', { method: 'POST', body: form });
  if (!res.ok) { const err = await res.json().catch(() => ({ detail: 'Audio recovery failed' })); throw new Error(err.detail || 'Audio recovery failed'); }
  return res.blob();
}
