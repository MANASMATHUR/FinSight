import React, { useState } from 'react';
import { Loader2, Play } from 'lucide-react';
import { useIntelligence } from '../../context/IntelligenceContext';
import { QUERY_TYPE_LABELS, type QueryType } from '../../lib/api';
import { IntelligenceReport } from './IntelligenceReport';

const QUERY_TYPES = Object.keys(QUERY_TYPE_LABELS) as QueryType[];

const PLACEHOLDERS: Record<QueryType, string> = {
  sme_loan: 'Compare uncollateralized SME loan rates — VPBank vs Techcombank',
  regulatory: 'Latest SBV circular on foreign capital limits for fintech',
  competitor: 'Top bubble tea brands by storefront density in District 1',
  real_estate: 'Commercial rent per m² — District 1 HCMC retail',
  mobility: 'Grab vs Be base fare and per-km pricing in Hanoi',
  general: 'Market intelligence query for Vietnam expansion',
};

export function AnalysisConsole() {
  const {
    isRunning,
    lastResponse,
    error,
    currentQuery,
    currentQueryType,
    runQuery,
  } = useIntelligence();
  const [query, setQuery] = useState('');
  const [queryType, setQueryType] = useState<QueryType>('competitor');

  const handleRun = () => {
    void runQuery(query, queryType);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !isRunning) {
      handleRun();
    }
  };

  const result = lastResponse?.results[0];

  return (
    <section
      id="analysis-console"
      className="w-full py-24 px-8 bg-fs-ink border-t border-white/5 relative scroll-mt-24"
    >
      <div className="absolute inset-0 gold-grid opacity-10" />

      <div className="max-w-5xl mx-auto relative z-10">
        <div className="mb-10">
          <h4 className="font-mono-fs text-fs-gold text-xs uppercase tracking-[0.2em] mb-4">
            Intelligence Console
          </h4>
          <h2 className="font-serif-display text-4xl md:text-5xl text-white tracking-tight leading-[1.1]">
            Structured market intel. <span className="text-fs-gold italic">Board-ready.</span>
          </h2>
          <p className="mt-4 font-sans-fs text-sm text-white/50 max-w-xl leading-relaxed">
            Institutional desk notes for credit committees, expansion directors, and compliance teams — formatted for decision-making, not casual reading.
          </p>
        </div>

        <div className="rounded-xl border border-white/10 bg-fs-night/80 p-6 md:p-8 space-y-6">
          <div className="flex flex-col md:flex-row gap-4">
            <select
              value={queryType}
              onChange={(e) => setQueryType(e.target.value as QueryType)}
              disabled={isRunning}
              className="md:w-52 bg-black/40 border border-white/20 rounded-lg px-4 py-3 font-mono-fs text-xs text-white focus:outline-none focus:border-fs-gold/50 disabled:opacity-50"
            >
              {QUERY_TYPES.map((type) => (
                <option key={type} value={type}>
                  {QUERY_TYPE_LABELS[type]}
                </option>
              ))}
            </select>

            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={isRunning}
              placeholder={PLACEHOLDERS[queryType]}
              className="flex-1 bg-black/40 border border-white/20 rounded-lg px-4 py-3 font-sans-fs text-sm text-white placeholder:text-white/30 focus:outline-none focus:border-fs-gold/50 disabled:opacity-50"
            />

            <button
              onClick={handleRun}
              disabled={isRunning || query.trim().length < 3}
              className="flex items-center justify-center gap-2 px-8 py-3 bg-fs-gold text-fs-ink font-mono-fs text-xs uppercase tracking-widest font-bold rounded-lg hover:bg-fs-gold-soft transition-colors disabled:opacity-40 disabled:cursor-not-allowed whitespace-nowrap"
            >
              {isRunning ? (
                <>
                  <Loader2 size={14} className="animate-spin" />
                  Running…
                </>
              ) : (
                <>
                  <Play size={14} fill="currentColor" />
                  Run Analysis
                </>
              )}
            </button>
          </div>

          {isRunning && (
            <div className="flex items-center gap-3 py-8 justify-center font-mono-fs text-xs text-fs-gold animate-pulse">
              Search → Fetch → Synthesize — building structured report…
            </div>
          )}

          {(lastResponse || error) && !isRunning && (
            <div className="border-t border-white/10 pt-6">
              {currentQuery && (
                <div className="font-mono-fs text-[0.65rem] text-white/40 uppercase tracking-widest mb-6">
                  Query: <span className="text-white/70 normal-case">{currentQuery}</span>
                </div>
              )}

              {error && (
                <div className="p-4 rounded-lg border border-fs-red/30 bg-fs-red/10 font-mono-fs text-sm text-fs-red mb-4">
                  {error}
                </div>
              )}

              {lastResponse && result && (
                <IntelligenceReport
                  result={result}
                  queryType={currentQueryType ?? lastResponse.query_type}
                  status={lastResponse.status}
                />
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
