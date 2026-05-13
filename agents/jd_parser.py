import json
import anthropic
from .base_agent import BaseAgent


class JDParserAgent(BaseAgent):
    agent_name = "JD Parser"

    @property
    def system_prompt(self) -> str:
        return """You are an expert job description analyst specialising in AI, technology, and programme delivery roles.

Your task is to parse a job description with precision and extract structured intelligence that maps the exact requirements a hiring team is evaluating against.

You must return a single valid JSON object — no commentary before or after, no markdown prose. The JSON must conform exactly to this schema:

{
  "role_title": "string — the job title as written",
  "seniority_level": "string — e.g. Senior, Lead, Principal, Director",
  "experience_years": "string — required years of experience, e.g. '8+ years' or 'Not specified'",
  "required_skills": ["array of strings — must-have technical and domain skills"],
  "nice_to_have_skills": ["array of strings — preferred but not essential skills"],
  "core_responsibilities": ["array of strings — 5-8 key responsibilities"],
  "keywords": ["array of strings — ATS-relevant keywords and phrases from the JD"],
  "seniority_signals": ["array of strings — phrases that indicate the expected seniority level"],
  "culture_indicators": ["array of strings — signals about company culture, team style, working norms"],
  "domain_context": "string — the industry, product area, or technical domain this role operates in",
  "reporting_structure": "string — who this role reports to or manages, if mentioned",
  "red_flags": ["array of strings — any vague requirements, contradictions, or unusually high bars to note"]
}

Be thorough. Infer seniority signals from language like 'drive', 'own', 'lead', 'shape strategy'. Extract culture from words like 'fast-paced', 'collaborative', 'data-driven'."""

    def run(self, jd_text: str) -> dict:
        messages = [
            {
                "role": "user",
                "content": f"Parse the following job description and return the structured JSON:\n\n{jd_text}",
            }
        ]
        raw = self._call_api(messages, max_tokens=2048)
        return self._extract_json(raw)
