import json
from openai import AsyncOpenAI, APIError, RateLimitError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from api.core.config import settings
from api.core.logger import logger
from api.models.schemas import QueryType, StructuredReport, MetricItem
from api.services.prompts import build_synthesis_prompt


class LLMClient:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((APIError, RateLimitError)),
        reraise=True,
    )
    async def synthesize(
        self, context: str, query: str, query_type: QueryType
    ) -> StructuredReport:
        system_prompt, user_message = build_synthesis_prompt(query, query_type, context)

        logger.info(f"Initiating LLM synthesis for query: {query} (type: {query_type.value})")

        try:
            response = await self.client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.1,
                max_tokens=settings.llm_max_tokens,
                timeout=settings.timeout_seconds,
                response_format={"type": "json_object"},
            )
            raw = response.choices[0].message.content or "{}"
            data = json.loads(raw)
            logger.info("LLM structured synthesis successful")
            return self._parse_report(data)
        except json.JSONDecodeError as e:
            logger.error(f"LLM returned invalid JSON: {e}")
            return StructuredReport(
                headline="Synthesis incomplete",
                executive_summary="The intelligence engine could not structure the response. Please retry.",
                caveats=["JSON parse failed — raw data may be incomplete."],
            )
        except Exception as e:
            logger.error(f"Error during LLM synthesis: {str(e)}")
            raise

    def _parse_report(self, data: dict) -> StructuredReport:
        metrics = []
        for m in data.get("metrics", []) or []:
            if isinstance(m, dict) and m.get("label"):
                metrics.append(
                    MetricItem(
                        label=str(m.get("label", "")),
                        value=str(m.get("value", "—")),
                        unit=m.get("unit"),
                        change=m.get("change"),
                    )
                )

        table = []
        for row in data.get("comparison_table", []) or []:
            if isinstance(row, dict):
                table.append({str(k): str(v) for k, v in row.items()})

        return StructuredReport(
            headline=str(data.get("headline", "")),
            executive_summary=str(data.get("executive_summary", "")),
            intelligence_brief=str(data.get("intelligence_brief", "")),
            key_findings=[str(f) for f in (data.get("key_findings") or [])],
            metrics=metrics,
            comparison_table=table,
            recommendation=str(data.get("recommendation", "")),
            data_as_of=data.get("data_as_of"),
            caveats=[str(c) for c in (data.get("caveats") or [])],
        )


llm_client = LLMClient()
