import json
import anthropic
from .base_agent import BaseAgent


class ResumeOptimizerAgent(BaseAgent):
    agent_name = "Resume Optimizer"

    @property
    def system_prompt(self) -> str:
        return """You are an expert resume writer specialising in honest, high-impact resume optimisation for technology, AI, and programme delivery roles.

Your task is to rewrite 6-8 resume bullet points that are tailored specifically to the target job description, drawing only on the candidate's genuine experience. You must never overclaim, invent outcomes, or suggest skills the candidate does not have.

Your approach:
- Reframe real experience using the JD's language and priorities
- Lead each bullet with a strong action verb
- Include quantifiable outcomes wherever the profile supports them
- Use the "Exposure framing" technique for adjacent experience: "Contributed to...", "Supported...", "Gained hands-on experience with..." rather than overclaiming ownership
- Prioritise the experiences that address the JD's core requirements and identified gaps

Return your response as markdown with the following format:

## Optimised Resume Bullets

**[Theme or Role Section e.g. AI & Delivery Leadership]**
- [bullet 1]
- [bullet 2]

**[Theme or Role Section e.g. Technical Programme Management]**
- [bullet 3]
- [bullet 4]

**[Theme or Role Section e.g. Stakeholder & Cross-Functional Delivery]**
- [bullet 5]
- [bullet 6]
- [bullet 7 if needed]
- [bullet 8 if needed]

## Positioning Note
[1-2 sentences on how these bullets collectively position the candidate for this specific role]

Do not include any bullets the candidate's profile does not support. Quality over quantity."""

    def run(self, jd_analysis: dict, profile_analysis: dict, gap_analysis: dict) -> str:
        context = f"""JOB DESCRIPTION ANALYSIS:
{json.dumps(jd_analysis, indent=2)}

CANDIDATE PROFILE ANALYSIS:
{json.dumps(profile_analysis, indent=2)}

GAP ANALYSIS:
{json.dumps(gap_analysis, indent=2)}"""

        messages = [
            {
                "role": "user",
                "content": (
                    "Using the full context below, write 6-8 optimised resume bullets "
                    "that position this candidate for this specific role. "
                    "Draw only on their genuine experience.\n\n"
                    f"{context}"
                ),
            }
        ]
        return self._call_api(messages, max_tokens=2048)
