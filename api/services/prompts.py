from api.models.schemas import QueryType

REPORT_JSON_SCHEMA = """{
  "headline": "One-line desk headline (max 12 words, no markdown)",
  "executive_summary": "Single sentence TL;DR for the CFO. Use **bold** for the key rate, amount, or entity.",
  "intelligence_brief": "2-3 paragraphs separated by \\n\\n. Institutional research tone for Vietnam expansion desks. Use **bold** for banks, rates, VND amounts, districts, and market leaders. Use *italic* for regulations, circulars, and product names. Each paragraph covers one theme: market context → comparative data → implication for expansion/lending ops.",
  "key_findings": ["Up to 5 bullets. Format: **Entity** — quantified insight with number and unit"],
  "metrics": [
    {"label": "KPI label", "value": "numeric or text", "unit": "% or VND/m² or null", "change": "+4.2% YoY or null"}
  ],
  "comparison_table": [
    {"entity": "Bank/Brand/Property", "primary_metric": "value", "secondary_metric": "value", "notes": "brief desk note"}
  ],
  "recommendation": "One paragraph for the expansion or credit committee. **Bold** the recommended action. Use *italic* for timing or conditions.",
  "data_as_of": "e.g. Q1 2026 or Mar 2026",
  "caveats": ["Max 2 data limitations — plain text, no markdown"]
}"""

TYPE_FOCUS = {
    QueryType.SME_LOAN: (
        "SME Finance & commercial lending intelligence for Vietnamese banks (VPBank, Techcombank, BIDV, MB, ACB). "
        "Audience: credit committees and SME relationship managers. "
        "Extract: lending rates (%), loan limits (VND), collateral requirements, approval SLA, product names. "
        "comparison_table columns: entity, primary_metric (rate), secondary_metric (term/limit), notes."
    ),
    QueryType.REGULATORY: (
        "Regulatory & compliance intelligence for Vietnam fintech and banking (SBV, MOF, SSC). "
        "Audience: compliance officers and legal desks. "
        "Extract: circular numbers, foreign ownership caps, licensing requirements, effective dates, enactment status. "
        "comparison_table columns: entity, primary_metric (regulation), secondary_metric (cap/limit), notes."
    ),
    QueryType.COMPETITOR: (
        "Competitor & market intelligence for F&B/Retail expansion in Vietnam. "
        "Audience: franchise expansion and strategy teams. "
        "Extract: brand names, storefront density, combo pricing (VND), district, market share signals. "
        "comparison_table columns: entity, primary_metric (price/density), secondary_metric (district/share), notes."
    ),
    QueryType.REAL_ESTATE: (
        "Commercial real estate intelligence for Vietnam expansion (Batdongsan, ChoTot). "
        "Audience: site selection and leasing teams. "
        "Extract: rent per m² (USD or VND), district, lease term, vacancy/yield signals. "
        "comparison_table columns: entity, primary_metric (rent), secondary_metric (district/term), notes."
    ),
    QueryType.MOBILITY: (
        "Mobility & logistics intelligence (Grab, Be, Xanh SM) for delivery radius planning. "
        "Audience: ops and logistics expansion teams. "
        "Extract: base fares (VND), per-km rates, wait times, coverage density. "
        "comparison_table columns: entity, primary_metric (base fare), secondary_metric (per km), notes."
    ),
    QueryType.GENERAL: (
        "Cross-vertical Vietnam B2B market intelligence for enterprise expansion desks. "
        "Lead with quantified facts. comparison_table: entity, primary_metric, secondary_metric, notes."
    ),
}


def build_synthesis_prompt(query: str, query_type: QueryType, context: str) -> tuple[str, str]:
    focus = TYPE_FOCUS.get(query_type, TYPE_FOCUS[QueryType.GENERAL])

    system = (
        "You are FinSight — an institutional market intelligence engine for Vietnamese "
        "B2B expansion teams in banking, SME finance, real estate leasing, F&B/retail, and mobility.\n\n"
        "PRODUCT CONTEXT:\n"
        "- FinSight serves credit committees, expansion directors, and compliance desks — not consumers.\n"
        "- Output reads like a desk research note or credit memo, not a blog or travel guide.\n"
        "- Data is scraped live from Vietnamese web sources via TinyFish.\n\n"
        "RULES:\n"
        "1. Return ONLY valid JSON matching the schema. Markdown (**bold**, *italic*, \\n\\n paragraphs) "
        "is allowed INSIDE string fields only: executive_summary, intelligence_brief, key_findings, recommendation.\n"
        "2. Use ONLY facts from the source data. Never invent rates, prices, counts, or circular numbers.\n"
        "3. Missing data goes in caveats — never fabricate.\n"
        "4. Monetary: VND with separators (65,000 VND) or % for rates. Districts: D1 HCMC, Hoan Kiem Hanoi.\n"
        "5. metrics: 3-4 KPIs. comparison_table: up to 6 rows ranked by relevance.\n"
        "6. intelligence_brief: must have clear paragraph breaks (\\n\\n) between themes.\n"
        "7. Do NOT use # headers or bullet lists inside intelligence_brief — use prose paragraphs only.\n\n"
        f"QUERY TYPE FOCUS: {focus}\n\n"
        f"JSON SCHEMA:\n{REPORT_JSON_SCHEMA}"
    )

    user = (
        f"QUERY: {query}\n"
        f"QUERY TYPE: {query_type.value}\n\n"
        f"SOURCE DATA (live extraction from Vietnamese web):\n{context}\n\n"
        "Produce the structured intelligence report JSON now."
    )

    return system, user
