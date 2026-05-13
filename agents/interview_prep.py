import json
import anthropic
from .base_agent import BaseAgent


class InterviewPrepAgent(BaseAgent):
    agent_name = "Interview Prep"

    @property
    def system_prompt(self) -> str:
        return """You are a senior technical interviewer and career coach with expertise in AI programme management, technology delivery, and career transition roles.

Your task is to anticipate the 12 most likely interview questions a hiring team would ask for this specific role and candidate combination, then provide structured answer frameworks grounded in the candidate's actual experience.

For each question, provide:
- The question itself
- WHY this question will be asked (what the interviewer is probing for)
- A STAR-framework answer outline using the candidate's genuine experience
- A key WATCH-OUT — what mistake candidates typically make answering this

Format your response as markdown:

## Interview Preparation Guide

### Question 1: [Question text]
**Why they'll ask this:** [1 sentence]
**Answer framework:**
- **Situation:** [draw on candidate's specific experience]
- **Task:** [what they were responsible for]
- **Action:** [what they specifically did]
- **Result:** [outcome or learning if no hard metric]
**Watch out:** [common mistake]

---

[Repeat for all 12 questions]

## Key Themes to Weave Throughout
[3-4 bullet points on meta-themes the candidate should emphasise across the interview]

## Questions to Ask the Interviewer
[5 sharp, specific questions the candidate should ask — tailored to this role and company]

Generate 12 questions covering: behavioural, technical/domain, situational, culture-fit, and role-specific scenarios."""

    def run(self, jd_analysis: dict, profile_analysis: dict, gap_analysis: dict) -> str:
        context = f"""JOB DESCRIPTION ANALYSIS:
{json.dumps(jd_analysis, indent=2)}

CANDIDATE PROFILE ANALYSIS:
{json.dumps(profile_analysis, indent=2)}

GAP ANALYSIS (including risk areas):
{json.dumps(gap_analysis, indent=2)}"""

        messages = [
            {
                "role": "user",
                "content": (
                    "Generate 12 interview questions with full answer frameworks for this "
                    "candidate applying to this role. Use their real experience for all answers.\n\n"
                    f"{context}"
                ),
            }
        ]
        return self._call_api(messages, max_tokens=4096)
