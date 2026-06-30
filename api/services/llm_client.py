from openai import AsyncOpenAI, APIError, RateLimitError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from api.core.config import settings
from api.core.logger import logger

class LLMClient:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((APIError, RateLimitError)),
        reraise=True
    )
    async def synthesize(self, context: str, query: str) -> str:
        system_prompt = (
            "You are FinSight, an expert Autonomous Banking Intelligence Agent focusing on the Vietnamese market. "
            "Your task is to analyze the provided raw market data (markdown scraped from bank/regulatory sites) "
            "and synthesize a highly professional, accurate, and concise intelligence report to answer the user's query. "
            "Do not hallucinate rates or terms that are not in the provided text."
        )
        user_message = f"Query: {query}\n\nMarket Data:\n{context}\n\nPlease synthesize the intelligence."

        logger.info(f"Initiating LLM synthesis for query: {query}")
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.2,
                max_tokens=1500,
                timeout=settings.timeout_seconds
            )
            logger.info("LLM synthesis successful")
            return response.choices[0].message.content or "No synthesis generated."
        except Exception as e:
            logger.error(f"Error during LLM synthesis: {str(e)}")
            raise

llm_client = LLMClient()
