import React from 'react';
import { useIntelligence } from '../../context/IntelligenceContext';
import type { QueryType } from '../../lib/api';

const QUERIES: { text: string; type: QueryType }[] = [
  { text: 'Rental rates - 200m² retail - District 1 HCMC', type: 'real_estate' },
  { text: 'Highlands vs Phuc Long pricing - Thao Dien', type: 'competitor' },
  { text: 'Grab vs Be delivery density - Ba Dinh Hanoi', type: 'mobility' },
  { text: 'Vacant F&B storefronts - Hoan Kiem - Q3 2026', type: 'competitor' },
];

export function TinyFishPipeline() {
  const {
    isRunning,
    activeStage,
    currentQuery,
    stageLogs,
    runQuery,
  } = useIntelligence();

  const activeQueryIndex = QUERIES.findIndex((q) => q.text === currentQuery);

  const handleChipClick = (idx: number) => {
    const item = QUERIES[idx];
    void runQuery(item.text, item.type);
  };

  return (
    <section
      id="engine"
      className="w-full py-32 px-8 bg-fs-night border-t border-white/5 relative scroll-mt-24"
    >
      <div className="absolute inset-0 gold-grid opacity-30 mask-image-bottom" />

      <div className="max-w-7xl mx-auto relative z-10">
        <div className="mb-16">
          <h4 className="font-mono-fs text-fs-gold text-xs uppercase tracking-[0.2em] mb-4">03 — The Engine</h4>
          <h2 className="font-serif-display text-4xl md:text-5xl text-white tracking-tight leading-[1.1]">
            One query. Three TinyFish stages.<br />
            <span className="text-fs-gold italic">Structured truth.</span>
          </h2>
        </div>

        <div className="flex flex-wrap gap-4 mb-16">
          {QUERIES.map((q, idx) => (
            <button
              key={idx}
              onClick={() => handleChipClick(idx)}
              disabled={isRunning}
              className={`px-5 py-2.5 rounded-full text-xs font-mono-fs transition-all border disabled:opacity-50 disabled:cursor-not-allowed ${
                activeQueryIndex === idx
                  ? 'border-fs-gold bg-fs-gold/10 text-fs-gold shadow-[0_0_15px_rgba(230,180,80,0.2)]'
                  : 'border-white/10 text-white/50 hover:text-white/80 hover:border-white/30 bg-black/40'
              }`}
            >
              {q.text}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 relative">
          <div className="hidden lg:block absolute top-[28px] left-[15%] right-[15%] h-[1px] bg-white/10 z-0">
            {activeStage && (
              <div
                className="h-full bg-fs-gold w-1/3 absolute transition-all duration-1000 shadow-[0_0_10px_#e6b450]"
                style={{
                  left:
                    activeStage === 'search'
                      ? '0%'
                      : activeStage === 'fetch'
                        ? '33%'
                        : '66%',
                  opacity: 0.8,
                }}
              />
            )}
          </div>

          <StageCard
            num="01"
            title="Search"
            sub="TinyFish Search API"
            desc="Dynamic market discovery"
            isActive={activeStage === 'search'}
            logs={stageLogs.search}
            isComplete={stageLogs.search.length > 0 && activeStage !== 'search'}
          />
          <StageCard
            num="02"
            title="Fetch"
            sub="TinyFish Fetch API"
            desc="Headless JS · anti-bot bypass"
            isActive={activeStage === 'fetch'}
            logs={stageLogs.fetch}
            isComplete={stageLogs.fetch.length > 0 && activeStage !== 'fetch'}
          />
          <StageCard
            num="03"
            title="Synthesize"
            sub="FinSight LLM Layer"
            desc="Token-efficient extraction"
            isActive={activeStage === 'synthesize'}
            logs={stageLogs.synthesize}
            isComplete={stageLogs.synthesize.length > 0 && activeStage !== 'synthesize'}
          />
        </div>
      </div>
    </section>
  );
}

function StageCard({
  num,
  title,
  sub,
  desc,
  isActive,
  logs,
  isComplete,
}: {
  num: string;
  title: string;
  sub: string;
  desc: string;
  isActive: boolean;
  logs: string[];
  isComplete: boolean;
}) {
  return (
    <div
      className={`relative p-8 rounded-xl border transition-all duration-500 bg-fs-ink z-10 min-h-[280px]
      ${isActive ? 'border-fs-gold shadow-[0_0_30px_rgba(230,180,80,0.15)]' : isComplete ? 'border-white/20' : 'border-white/5'}
    `}
    >
      <div
        className={`absolute top-6 right-6 w-2 h-2 rounded-full transition-all duration-300
        ${isActive ? 'bg-fs-gold scale-150 animate-pulse shadow-[0_0_8px_#e6b450]' : isComplete ? 'bg-fs-gold/50' : 'bg-white/10'}
      `}
      />

      <div className="font-mono-fs text-[0.65rem] text-white/40 mb-4">{num}</div>
      <h3 className="font-serif-display text-3xl text-white mb-1">{title}</h3>
      <div className="font-sans-fs font-semibold text-fs-gold text-[0.65rem] uppercase tracking-widest mb-1">{sub}</div>
      <div className="font-sans-fs text-white/50 text-xs mb-8 pb-6 border-b border-white/10">{desc}</div>

      <div className="font-mono-fs text-[0.65rem] text-white/70 space-y-2">
        {logs.length === 0 && !isActive && (
          <div className="text-white/30 italic">Waiting for query…</div>
        )}
        {logs.map((log, i) => (
          <div key={i} className="animate-in fade-in slide-in-from-bottom-2 duration-300">
            {log}
          </div>
        ))}
        {isActive && (
          <div className="opacity-50 animate-pulse">_</div>
        )}
      </div>
    </div>
  );
}
