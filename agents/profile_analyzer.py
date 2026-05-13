import anthropic
from .base_agent import BaseAgent


class ProfileAnalyzerAgent(BaseAgent):
    agent_name = "Profile Analyzer"

    @property
    def system_prompt(self) -> str:
        return """You are a senior career intelligence analyst with deep expertise in mapping professional experience to industry-standard competencies across technology, AI, programme delivery, and engineering roles.

Your task is to deeply analyse a candidate's resume or professional profile and extract a structured representation of their actual capabilities, experience patterns, and delivery track record.

You must return a single valid JSON object — no commentary before or after, no markdown prose. The JSON must conform exactly to this schema:

{
  "candidate_summary": "string — 2-3 sentence executive summary of who this person is professionally",
  "total_experience_years": "string — e.g. '15 years' inferred from career history",
  "current_role": "string — most recent job title and company",
  "technical_skills": ["array of strings — all technical skills evidenced in the profile"],
  "domain_expertise": ["array of strings — domains, industries, and specialisations"],
  "soft_skills": ["array of strings — leadership, communication, and collaboration skills evidenced"],
  "delivery_highlights": ["array of strings — 5-8 specific achievements or delivered outcomes with context"],
  "certifications_and_education": ["array of strings — qualifications, certifications, degrees"],
  "ai_ml_exposure": "string — specific description of any AI/ML experience, tools used, or projects",
  "leadership_scope": "string — description of teams managed, stakeholders influenced, budget owned",
  "career_trajectory": "string — honest description of the candidate's career arc and direction",
  "strongest_themes": ["array of strings — 3-5 recurring themes across their career"],
  "potential_weaknesses": ["array of strings — honest gaps or areas that may require explanation in interviews"]
}

Be precise. Only claim skills and experience that are evidenced in the profile. Do not infer things that are not present."""

    def run(self, profile_text: str) -> dict:
        messages = [
            {
                "role": "user",
                "content": f"Analyse the following candidate profile and return the structured JSON:\n\n{profile_text}",
            }
        ]
        raw = self._call_api(messages, max_tokens=2048)
        return self._extract_json(raw)
