import React, {
  createContext,
  useCallback,
  useContext,
  useRef,
  useState,
} from 'react';
import { toast } from 'sonner';
import {
  runIntelligenceQuery,
  type QueryResponse,
  type QueryType,
} from '../lib/api';

export type PipelineStage = 'search' | 'fetch' | 'synthesize';

export interface StageLogs {
  search: string[];
  fetch: string[];
  synthesize: string[];
}

interface IntelligenceContextValue {
  isRunning: boolean;
  activeStage: PipelineStage | null;
  currentQuery: string | null;
  currentQueryType: QueryType | null;
  lastResponse: QueryResponse | null;
  error: string | null;
  stageLogs: StageLogs;
  runQuery: (query: string, queryType: QueryType) => Promise<void>;
}

const emptyLogs: StageLogs = { search: [], fetch: [], synthesize: [] };

const IntelligenceContext = createContext<IntelligenceContextValue | null>(null);

const STAGE_DELAYS_MS = 2000;

function buildLogsFromResponse(
  query: string,
  response: QueryResponse
): StageLogs {
  const result = response.results[0];
  const sources = result?.source_urls ?? [];
  const structured = result?.structured;

  return {
    search: [
      `→ query: "${query.slice(0, 60)}${query.length > 60 ? '…' : ''}"`,
      `→ type: ${response.query_type ?? 'general'}`,
      sources.length > 0
        ? `→ discovered ${sources.length} source(s)`
        : '→ no sources returned',
    ],
    fetch: sources.length
      ? sources.map((url, i) => {
          try {
            const host = new URL(url).hostname.replace('www.', '');
            return `→ fetched [${i + 1}] ${host}`;
          } catch {
            return `→ fetched [${i + 1}] ${url}`;
          }
        })
      : ['→ no pages fetched'],
    synthesize: structured
      ? [
          `→ headline: ${structured.headline}`,
          structured.intelligence_brief
            ? `→ brief: ${structured.intelligence_brief.replace(/\*\*/g, '').slice(0, 80)}…`
            : `→ ${structured.metrics.length} KPIs extracted`,
          `→ ${structured.key_findings.length} findings · structured report ✓`,
        ]
      : [
          result?.summary
            ? `→ summary: ${result.summary.slice(0, 100)}…`
            : '→ synthesis unavailable',
          '→ delivered ✓',
        ],
  };
}

export function IntelligenceProvider({ children }: { children: React.ReactNode }) {
  const [isRunning, setIsRunning] = useState(false);
  const [activeStage, setActiveStage] = useState<PipelineStage | null>(null);
  const [currentQuery, setCurrentQuery] = useState<string | null>(null);
  const [currentQueryType, setCurrentQueryType] = useState<QueryType | null>(null);
  const [lastResponse, setLastResponse] = useState<QueryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [stageLogs, setStageLogs] = useState<StageLogs>(emptyLogs);
  const runIdRef = useRef(0);

  const runQuery = useCallback(async (query: string, queryType: QueryType) => {
    const trimmed = query.trim();
    if (trimmed.length < 3) {
      toast.error('Query must be at least 3 characters.');
      return;
    }

    const runId = ++runIdRef.current;
    setIsRunning(true);
    setError(null);
    setCurrentQuery(trimmed);
    setCurrentQueryType(queryType);
    setLastResponse(null);
    setStageLogs(emptyLogs);
    setActiveStage('search');

    const stageTimer = window.setInterval(() => {
      if (runIdRef.current !== runId) return;
      setActiveStage((prev) => {
        if (prev === 'search') return 'fetch';
        if (prev === 'fetch') return 'synthesize';
        return prev;
      });
    }, STAGE_DELAYS_MS);

    try {
      const response = await runIntelligenceQuery(trimmed, queryType);
      if (runIdRef.current !== runId) return;

      setLastResponse(response);
      setStageLogs(buildLogsFromResponse(trimmed, response));
      setActiveStage(null);

      if (response.status === 'success') {
        toast.success('Analysis complete.');
      } else {
        toast.error(`Analysis finished with status: ${response.status}`);
      }
    } catch (err) {
      if (runIdRef.current !== runId) return;
      const message = err instanceof Error ? err.message : 'Query failed.';
      setError(message);
      setActiveStage(null);
      setStageLogs({
        search: [`→ query failed: ${message}`],
        fetch: [],
        synthesize: [],
      });
      toast.error(message);
    } finally {
      window.clearInterval(stageTimer);
      if (runIdRef.current === runId) {
        setIsRunning(false);
      }
    }
  }, []);

  return (
    <IntelligenceContext.Provider
      value={{
        isRunning,
        activeStage,
        currentQuery,
        currentQueryType,
        lastResponse,
        error,
        stageLogs,
        runQuery,
      }}
    >
      {children}
    </IntelligenceContext.Provider>
  );
}

export function useIntelligence() {
  const ctx = useContext(IntelligenceContext);
  if (!ctx) {
    throw new Error('useIntelligence must be used within IntelligenceProvider');
  }
  return ctx;
}
