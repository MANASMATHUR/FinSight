export type QueryType =
  | 'sme_loan'
  | 'regulatory'
  | 'competitor'
  | 'real_estate'
  | 'mobility'
  | 'general';

export interface MetricItem {
  label: string;
  value: string;
  unit?: string | null;
  change?: string | null;
}

export interface StructuredReport {
  headline: string;
  executive_summary: string;
  intelligence_brief: string;
  key_findings: string[];
  metrics: MetricItem[];
  comparison_table: Record<string, string>[];
  recommendation: string;
  data_as_of?: string | null;
  caveats: string[];
}

export interface IntelligenceResult {
  title: string;
  summary: string;
  structured?: StructuredReport | null;
  source_urls: string[];
  confidence_score?: number;
}

export interface QueryResponse {
  status: string;
  results: IntelligenceResult[];
  analysis: string;
  query_type?: QueryType;
}

export interface ApiError {
  error: {
    code: string;
    message: string;
  };
}

export const DRAWER_QUERY_TYPES: Record<string, QueryType> = {
  'market-intel': 'competitor',
  'sme-finance': 'sme_loan',
  regulatory: 'regulatory',
};

export const QUERY_TYPE_LABELS: Record<QueryType, string> = {
  sme_loan: 'SME Finance',
  regulatory: 'Regulatory',
  competitor: 'Competitor Intel',
  real_estate: 'Real Estate',
  mobility: 'Mobility',
  general: 'General',
};

function getApiBase(): string {
  const envBase = import.meta.env.VITE_API_BASE_URL;
  if (envBase && typeof envBase === 'string' && envBase.length > 0) {
    return envBase.replace(/\/$/, '');
  }
  return '';
}

export function apiUrl(path: string): string {
  const base = getApiBase();
  return base ? `${base}${path}` : path;
}

export async function runIntelligenceQuery(
  query: string,
  queryType: QueryType
): Promise<QueryResponse> {
  const res = await fetch(apiUrl('/api/v1/intelligence/query'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, query_type: queryType }),
  });

  if (!res.ok) {
    const body = (await res.json().catch(() => null)) as
      | ApiError
      | { detail?: string }
      | null;
    const message =
      (body && 'error' in body && body.error?.message) ||
      (body && 'detail' in body && typeof body.detail === 'string' ? body.detail : null) ||
      `Request failed with status ${res.status}`;
    throw new Error(message);
  }

  return res.json() as Promise<QueryResponse>;
}

export function scrollToSection(id: string) {
  const el = document.getElementById(id);
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

export function formatStructuredJson(report: StructuredReport): string {
  return JSON.stringify(
    {
      headline: report.headline,
      executive_summary: report.executive_summary,
      intelligence_brief: report.intelligence_brief,
      metrics: report.metrics,
      comparison_table: report.comparison_table,
      key_findings: report.key_findings,
      recommendation: report.recommendation,
      data_as_of: report.data_as_of,
    },
    null,
    2
  );
}
