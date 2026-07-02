import React from 'react';
import { AlertTriangle, ArrowRight, TrendingUp } from 'lucide-react';
import type { IntelligenceResult, QueryType } from '../../lib/api';
import { QUERY_TYPE_LABELS } from '../../lib/api';
import { MarkdownContent } from '../MarkdownContent';

interface IntelligenceReportProps {
  result: IntelligenceResult;
  queryType?: QueryType | null;
  status: string;
  compact?: boolean;
}

function formatColumnHeader(key: string): string {
  const labels: Record<string, string> = {
    entity: 'Entity',
    primary_metric: 'Primary',
    secondary_metric: 'Secondary',
    notes: 'Desk Notes',
    rate: 'Rate',
    term: 'Term',
    price_vnd: 'Price (VND)',
    rent: 'Rent',
    district: 'District',
    regulation: 'Regulation',
    cap_or_limit: 'Cap / Limit',
    status: 'Status',
  };
  return labels[key] ?? key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

export function IntelligenceReport({
  result,
  queryType,
  status,
  compact = false,
}: IntelligenceReportProps) {
  const report = result.structured;

  if (!report) {
    return (
      <div className="p-5 rounded-lg bg-black/40 border border-white/10">
        <MarkdownContent variant="body">{result.summary}</MarkdownContent>
      </div>
    );
  }

  const tableColumns =
    report.comparison_table.length > 0
      ? Object.keys(report.comparison_table[0])
      : [];

  const sectionGap = compact ? 'space-y-4' : 'space-y-6';

  return (
    <div className={`${sectionGap} ${compact ? '' : 'mt-1'}`}>
      <div className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          {queryType && (
            <span className="px-2.5 py-1 rounded font-mono-fs text-[0.6rem] uppercase tracking-widest bg-fs-gold/15 text-fs-gold border border-fs-gold/30">
              {QUERY_TYPE_LABELS[queryType]}
            </span>
          )}
          <span
            className={`px-2.5 py-1 rounded font-mono-fs text-[0.6rem] uppercase tracking-widest ${
              status === 'success'
                ? 'bg-fs-cyan/15 text-fs-cyan border border-fs-cyan/30'
                : 'bg-fs-red/15 text-fs-red border border-fs-red/30'
            }`}
          >
            {status}
          </span>
          {result.confidence_score != null && (
            <span className="font-mono-fs text-[0.6rem] text-white/40">
              Confidence {(result.confidence_score * 100).toFixed(0)}%
            </span>
          )}
          {report.data_as_of && (
            <span className="font-mono-fs text-[0.6rem] text-white/35 uppercase tracking-widest">
              · As of {report.data_as_of}
            </span>
          )}
        </div>
        <h3 className="font-serif-display text-2xl md:text-3xl text-white leading-snug">
          {report.headline || result.title}
        </h3>
      </div>

      {report.executive_summary && (
        <div className="px-5 py-4 rounded-xl border-l-2 border-fs-gold bg-fs-gold/5">
          <div className="font-mono-fs text-[0.6rem] text-fs-gold uppercase tracking-widest mb-3">
            Desk Summary
          </div>
          <MarkdownContent variant="compact">{report.executive_summary}</MarkdownContent>
        </div>
      )}

      {report.intelligence_brief && (
        <div className="px-5 py-5 rounded-xl border border-white/10 bg-black/25">
          <div className="font-mono-fs text-[0.6rem] text-fs-gold uppercase tracking-widest mb-4">
            Intelligence Brief
          </div>
          <MarkdownContent variant="brief">{report.intelligence_brief}</MarkdownContent>
        </div>
      )}

      {report.metrics.length > 0 && (
        <div className="space-y-3">
          <div className="font-mono-fs text-[0.6rem] text-fs-gold uppercase tracking-widest">
            Key Metrics
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {report.metrics.map((m, i) => (
              <div
                key={i}
                className="p-4 rounded-lg border border-white/10 bg-black/30"
              >
                <div className="font-mono-fs text-[0.55rem] text-white/40 uppercase tracking-widest mb-2.5 truncate">
                  {m.label}
                </div>
                <div className="font-serif-display text-xl text-fs-gold leading-tight">
                  {m.value}
                  {m.unit && (
                    <span className="font-mono-fs text-[0.65rem] text-white/50 ml-1.5">
                      {m.unit}
                    </span>
                  )}
                </div>
                {m.change && (
                  <div className="flex items-center gap-1 mt-2 font-mono-fs text-[0.6rem] text-fs-cyan">
                    <TrendingUp size={10} />
                    {m.change}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {report.comparison_table.length > 0 && (
        <div className="rounded-xl border border-white/10 overflow-hidden">
          <div className="px-4 py-3 bg-white/5 border-b border-white/10 font-mono-fs text-[0.6rem] text-fs-gold uppercase tracking-widest">
            Comparative Desk View
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-white/10">
                  {tableColumns.map((col) => (
                    <th
                      key={col}
                      className="px-4 py-3 font-mono-fs text-[0.6rem] text-white/40 uppercase tracking-wider whitespace-nowrap"
                    >
                      {formatColumnHeader(col)}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {report.comparison_table.map((row, i) => (
                  <tr
                    key={i}
                    className="border-b border-white/5 last:border-0 hover:bg-white/[0.03] transition-colors"
                  >
                    {tableColumns.map((col) => (
                      <td
                        key={col}
                        className={`px-4 py-3.5 font-sans-fs text-sm ${
                          col === 'entity'
                            ? 'text-white font-medium whitespace-nowrap'
                            : 'text-white/75'
                        }`}
                      >
                        {row[col] || '—'}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {report.key_findings.length > 0 && (
        <div className="space-y-3">
          <div className="font-mono-fs text-[0.6rem] text-fs-gold uppercase tracking-widest">
            Key Findings
          </div>
          <ul className="space-y-3">
            {report.key_findings.map((finding, i) => (
              <li
                key={i}
                className="flex gap-4 px-4 py-3 rounded-lg border border-white/5 bg-black/20"
              >
                <span className="text-fs-gold font-mono-fs text-xs mt-0.5 shrink-0 tabular-nums">
                  {String(i + 1).padStart(2, '0')}
                </span>
                <div className="flex-1 min-w-0">
                  <MarkdownContent variant="compact">{finding}</MarkdownContent>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {report.recommendation && (
        <div className="flex gap-4 p-5 rounded-xl border border-fs-cyan/25 bg-fs-cyan/5">
          <ArrowRight size={18} className="text-fs-cyan shrink-0 mt-1" />
          <div className="flex-1 min-w-0 space-y-3">
            <div className="font-mono-fs text-[0.6rem] text-fs-cyan uppercase tracking-widest">
              Desk Recommendation
            </div>
            <MarkdownContent variant="body">{report.recommendation}</MarkdownContent>
          </div>
        </div>
      )}

      {report.caveats.length > 0 && (
        <div className="flex gap-3 px-4 py-3 rounded-lg border border-white/10 bg-black/20">
          <AlertTriangle size={14} className="text-white/40 shrink-0 mt-0.5" />
          <ul className="space-y-1.5">
            {report.caveats.map((c, i) => (
              <li key={i} className="font-mono-fs text-[0.65rem] text-white/45 leading-relaxed">
                {c}
              </li>
            ))}
          </ul>
        </div>
      )}

      {result.source_urls.length > 0 && (
        <div className="pt-4 border-t border-white/10 space-y-2.5">
          <div className="font-mono-fs text-[0.6rem] text-white/30 uppercase tracking-widest">
            Sources ({result.source_urls.length})
          </div>
          <div className="flex flex-wrap gap-2">
            {result.source_urls.map((url) => {
              let host = url;
              try {
                host = new URL(url).hostname.replace('www.', '');
              } catch {}
              return (
                <a
                  key={url}
                  href={url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-2.5 py-1 rounded-full border border-white/10 font-mono-fs text-[0.6rem] text-fs-cyan hover:border-fs-gold/40 hover:text-fs-gold transition-colors"
                >
                  {host}
                </a>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
