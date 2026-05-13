import os
from typing import Callable, Optional
import anthropic

from agents import (
    JDParserAgent,
    ProfileAnalyzerAgent,
    GapAnalyzerAgent,
    ResumeOptimizerAgent,
    InterviewPrepAgent,
    ReportGeneratorAgent,
)


class PipelineOrchestrator:
    """
    Runs the six-agent JobFit Intelligence pipeline in sequence,
    threading context from each agent into the next.
    """

    STAGES = [
        ("jd_parser", "JD Parser", "Extracting requirements from the job description…"),
        ("profile_analyzer", "Profile Analyzer", "Analysing candidate profile and experience…"),
        ("gap_analyzer", "Gap Analyzer", "Comparing profile against JD requirements…"),
        ("resume_optimizer", "Resume Optimizer", "Crafting optimised resume bullets…"),
        ("interview_prep", "Interview Prep", "Generating interview questions and frameworks…"),
        ("report_generator", "Report Generator", "Compiling the final intelligence report…"),
    ]

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.state: dict = {}

    def run(
        self,
        jd_text: str,
        profile_text: str,
        progress_callback: Optional[Callable[[str, str, int, int], None]] = None,
    ) -> dict:
        """
        Execute the full pipeline.

        progress_callback receives (stage_key, stage_label, current_step, total_steps).
        Returns a dict containing all agent outputs keyed by stage name.
        """
        total = len(self.STAGES)
        results: dict = {}

        agents = {
            "jd_parser": JDParserAgent(self.client, self.model),
            "profile_analyzer": ProfileAnalyzerAgent(self.client, self.model),
            "gap_analyzer": GapAnalyzerAgent(self.client, self.model),
            "resume_optimizer": ResumeOptimizerAgent(self.client, self.model),
            "interview_prep": InterviewPrepAgent(self.client, self.model),
            "report_generator": ReportGeneratorAgent(self.client, self.model),
        }

        for step, (key, label, description) in enumerate(self.STAGES, start=1):
            if progress_callback:
                progress_callback(key, description, step, total)

            agent = agents[key]

            if key == "jd_parser":
                output = agent.run(jd_text=jd_text)

            elif key == "profile_analyzer":
                output = agent.run(profile_text=profile_text)

            elif key == "gap_analyzer":
                output = agent.run(
                    jd_analysis=results["jd_parser"],
                    profile_analysis=results["profile_analyzer"],
                )

            elif key == "resume_optimizer":
                output = agent.run(
                    jd_analysis=results["jd_parser"],
                    profile_analysis=results["profile_analyzer"],
                    gap_analysis=results["gap_analyzer"],
                )

            elif key == "interview_prep":
                output = agent.run(
                    jd_analysis=results["jd_parser"],
                    profile_analysis=results["profile_analyzer"],
                    gap_analysis=results["gap_analyzer"],
                )

            elif key == "report_generator":
                output = agent.run(
                    jd_analysis=results["jd_parser"],
                    profile_analysis=results["profile_analyzer"],
                    gap_analysis=results["gap_analyzer"],
                    resume_bullets=results["resume_optimizer"],
                    interview_prep=results["interview_prep"],
                )

            results[key] = output

        return results
