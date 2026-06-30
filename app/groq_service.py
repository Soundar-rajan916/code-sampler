import asyncio
import json
import logging

from groq import APIConnectionError, APITimeoutError, Groq, RateLimitError
from pydantic import ValidationError

from app.config import Settings
from app.models import CodeExtractionResponse, RawDocumentation
from app.prompts import NO_CODE_EXAMPLES_MESSAGE, SYSTEM_PROMPT, build_user_prompt
from app.utils import parse_json_content


logger = logging.getLogger(__name__)


class GroqTimeoutException(Exception):
    pass


class InvalidLLMResponseException(Exception):
    pass


class GroqService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = Groq(api_key=settings.groq_api_key)

    async def extract_code_examples(self, raw_documentation: RawDocumentation) -> CodeExtractionResponse:
        if not raw_documentation.code_examples:
            return CodeExtractionResponse(
                code_examples=[],
                message=NO_CODE_EXAMPLES_MESSAGE,
            )

        payload = raw_documentation.model_dump(mode="json")
        body = json.dumps(payload, ensure_ascii=True)

        last_error: Exception | None = None
        for attempt in range(1, self.settings.groq_max_retries + 1):
            try:
                logger.info(
                    "Calling Groq for code extraction",
                    extra={"attempt": attempt, "url": str(raw_documentation.url)},
                )
                response_text = await asyncio.wait_for(
                    asyncio.to_thread(self._complete, body),
                    timeout=self.settings.groq_timeout_seconds,
                )
                parsed = parse_json_content(response_text)
                return self._normalize_response(parsed)
            except (asyncio.TimeoutError, APITimeoutError) as exc:
                last_error = exc
                logger.warning("Groq timeout", extra={"attempt": attempt})
            except (APIConnectionError, RateLimitError) as exc:
                last_error = exc
                logger.warning("Groq transient error", extra={"attempt": attempt, "error": str(exc)})
            except (json.JSONDecodeError, ValueError, ValidationError) as exc:
                logger.warning("Groq returned unparsable content", extra={"preview": response_text[:500] if 'response_text' in locals() else ""})
                raise InvalidLLMResponseException("Groq returned invalid JSON") from exc

            if attempt < self.settings.groq_max_retries:
                await asyncio.sleep(attempt)

        raise GroqTimeoutException("Groq request failed after retries") from last_error

    def _complete(self, body: str) -> str:
        completion = self.client.chat.completions.create(
            model=self.settings.groq_model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(body)},
            ],
            temperature=0,
        )
        content = completion.choices[0].message.content
        if not content:
            raise InvalidLLMResponseException("Empty response from Groq")
        return content

    def _normalize_response(self, parsed: object) -> CodeExtractionResponse:
        if isinstance(parsed, list):
            parsed = {"code_examples": parsed}
        if not isinstance(parsed, dict):
            raise ValueError("LLM response must be a JSON object")

        raw_examples = parsed.get("code_examples")
        if not isinstance(raw_examples, list):
            raise ValueError("LLM response missing code_examples list")

        code_examples = []
        for item in raw_examples:
            if not isinstance(item, dict):
                continue

            title = item.get("title")
            language = item.get("language")
            code = item.get("code")
            if not all(isinstance(value, str) and value.strip() for value in (title, language, code)):
                continue

            code_examples.append(
                {
                    "title": title.strip(),
                    "language": language.strip(),
                    "code": code,
                }
            )

        if not code_examples:
            return CodeExtractionResponse(
                code_examples=[],
                message=NO_CODE_EXAMPLES_MESSAGE,
            )

        # ponytail: drop malformed items instead of failing the whole request.
        return CodeExtractionResponse.model_validate({"code_examples": code_examples})
