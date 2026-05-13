import time
import json
import re
from abc import ABC, abstractmethod
from typing import Optional
import anthropic


class BaseAgent(ABC):
    def __init__(self, client: anthropic.Anthropic, model: str = "claude-sonnet-4-6"):
        self.client = client
        self.model = model
        self.max_retries = 3
        self.retry_delay = 2

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        pass

    @property
    @abstractmethod
    def agent_name(self) -> str:
        pass

    @abstractmethod
    def run(self, **kwargs) -> dict:
        pass

    def _call_api(self, messages: list, max_tokens: int = 4096) -> str:
        last_error = None
        for attempt in range(self.max_retries):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    system=self.system_prompt,
                    messages=messages,
                )
                return response.content[0].text
            except anthropic.RateLimitError as e:
                last_error = e
                wait = self.retry_delay * (attempt + 1) * 2
                time.sleep(wait)
            except anthropic.APIStatusError as e:
                last_error = e
                if e.status_code in (500, 502, 503, 529):
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
            except anthropic.APIConnectionError as e:
                last_error = e
                time.sleep(self.retry_delay * (attempt + 1))
        raise RuntimeError(
            f"{self.agent_name} failed after {self.max_retries} attempts: {last_error}"
        )

    def _extract_json(self, text: str) -> dict:
        """Extract JSON from a response that may contain markdown code fences."""
        # Strip all code fence markers (```json, ```, etc.) regardless of position
        cleaned = re.sub(r"```(?:json)?\s*", "", text)
        cleaned = cleaned.replace("```", "").strip()

        # Attempt 1: parse the whole cleaned string
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Attempt 2: locate the first {...} block and parse that
        brace_match = re.search(r"\{[\s\S]*\}", cleaned)
        if brace_match:
            try:
                return json.loads(brace_match.group(0))
            except json.JSONDecodeError:
                pass

        # Fallback: return a structured error dict so the pipeline keeps running
        return {
            "_parse_error": True,
            "_agent": self.agent_name,
            "_error": f"{self.agent_name}: could not parse JSON from model response",
            "_raw_response": text[:800],
        }
