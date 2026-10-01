import React from 'react';
import { Activity, ScanSearch, Waves, Timer, BrainCircuit, Binary, ShieldCheck, Database } from 'lucide-react';

type Stage = { label: string; detail: string; status: 'ready' | 'working' | 'pending' | 'unknown'; icon: React.ComponentType<{ className?: string }> };

export const PipelineStageRail: React.FC<{ sampleRateKnown: boolean; hasSignal: boolean; timingKnown: boolean; modulation: string; bits: number; fec: string }> = ({ sampleRateKnown, hasSignal, timingKnown, modulation, bits, fec }) => {
  const stages: Stage[] = [
    { label: 'INGEST', detail: sampleRateKnown ? 'Metadata locked' : 'Waveform-only mode', status: sampleRateKnown ? 'ready' : 'unknown', icon: Database },
    { label: 'DETECT', detail: hasSignal ? 'Signal region found' : 'Scanning waveform', status: hasSignal ? 'ready' : 'working', icon: ScanSearch },
    { label: 'SPECTRUM', detail: 'BW / SNR / occupancy', status: 'ready', icon: Waves },
    { label: 'TIMING', detail: timingKnown ? 'Symbol timing locked' : 'Awaiting lock', status: timingKnown ? 'ready' : 'pending', icon: Timer },
    { label: 'MODULATION', detail: modulation || 'Candidate search', status: modulation && modulation !== 'UNKNOWN' ? 'ready' : 'working', icon: BrainCircuit },
    { label: 'BITS', detail: String(bits) + ' recovered', status: bits > 0 ? 'ready' : 'pending', icon: Binary },
    { label: 'FEC', detail: fec || 'Not validated', status: fec && fec.toLowerCase().includes('unknown') ? 'pending' : 'ready', icon: ShieldCheck },
    { label: 'RECOVERY', detail: bits > 0 ? 'Payload candidate' : 'No payload yet', status: bits > 0 ? 'ready' : 'pending', icon: Activity },
  ];
  return <div className="glass-card p-4 overflow-x-auto"><div className="min-w-[900px] flex items-stretch gap-2">{stages.map((s,i)=>{const Icon=s.icon;let cls='flex-1 rounded-lg border p-3 ';cls += s.status==='ready' ? 'border-cyan-400/40 bg-cyan-400/5' : s.status==='working' ? 'border-amber-300/40 bg-amber-300/5' : s.status==='unknown' ? 'border-white/20 bg-white/5' : 'border-white/10 bg-white/[0.03]';return <React.Fragment key={s.label}><div className={cls}><div className="flex items-center justify-between gap-2"><span className="text-[9px] font-mono tracking-[0.18em] text-white/50">0{i+1}</span><Icon className="h-4 w-4 text-white/70" /></div><div className="mt-2 text-[10px] font-bold text-white">{s.label}</div><div className="mt-1 text-[9px] text-white/50">{s.detail}</div></div>{i<stages.length-1&&<div className="self-center text-white/20">→</div>}</React.Fragment>})}</div></div>;
};
