# 🎯 JobFit Intelligence

A production-grade **multi-agent AI system** for career matching and interview preparation. Paste a job description and your resume — six specialised Claude AI agents run in sequence and deliver a comprehensive career intelligence report.

Built to demonstrate multi-agent AI orchestration for real-world career intelligence applications.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Streamlit UI (app.py)                        │
│    JD Input ──────────────────────────────── Profile Input          │
│         │                                         │                 │
│         └──────────── PipelineOrchestrator ───────┘                 │
│                         (pipeline/orchestrator.py)                  │
└────────────────────────────┬────────────────────────────────────────┘
                             │  Context flows forward →
                             ▼
        ┌────────────────────────────────────────┐
        │          AGENT PIPELINE                │
        │                                        │
        │  1. JDParserAgent                      │
        │     └─ Structured JD analysis (JSON)   │
        │              │                         │
        │              ▼                         │
        │  2. ProfileAnalyzerAgent               │
        │     └─ Structured profile map (JSON)   │
        │              │                         │
        │              ▼                         │
        │  3. GapAnalyzerAgent                   │
        │     └─ Fit score + gap analysis (JSON) │
        │              │                         │
        │              ▼                         │
        │  4. ResumeOptimizerAgent               │
        │     └─ Tailored bullet points (MD)     │
        │              │                         │
        │              ▼                         │
        │  5. InterviewPrepAgent                 │
        │     └─ 12 Q&As + frameworks (MD)       │
        │              │                         │
        │              ▼                         │
        │  6. ReportGeneratorAgent               │
        │     └─ Full intelligence report (MD)   │
        └────────────────────────────────────────┘
                             │
                             ▼
              ┌──────────────────────────┐
              │  Tabbed Report Display   │
              │  + Download as Markdown  │
              └──────────────────────────┘
```

Each agent inherits from `BaseAgent`, receives the full context of all previous agent outputs via the orchestrator, and is given a precise system prompt that defines its analytical role.

---

## Agent Descriptions

| # | Agent | Input | Output |
|---|-------|-------|--------|
| 1 | **JD Parser** | Raw job description text | Structured JSON: required skills, seniority signals, culture indicators, ATS keywords |
| 2 | **Profile Analyzer** | Raw resume/profile text | Structured JSON: skills map, delivery highlights, AI exposure, career trajectory |
| 3 | **Gap Analyzer** | JD analysis + Profile analysis | Fit score (0–100), strong matches, genuine gaps, positioning opportunities |
| 4 | **Resume Optimizer** | JD + Profile + Gap analysis | 6–8 rewritten bullet points tailored to the JD using honest exposure framing |
| 5 | **Interview Prep** | JD + Profile + Gap analysis | 12 role-specific questions with STAR-framework answer guides and watch-outs |
| 6 | **Report Generator** | All agent outputs | Full structured markdown career intelligence report |

---

## Project Structure

```
jobfit-intelligence/
├── app.py                    # Streamlit UI entry point
├── agents/
│   ├── __init__.py
│   ├── base_agent.py         # Base class: retry logic, JSON extraction, API calls
│   ├── jd_parser.py
│   ├── profile_analyzer.py
│   ├── gap_analyzer.py
│   ├── resume_optimizer.py
│   ├── interview_prep.py
│   └── report_generator.py
├── pipeline/
│   ├── __init__.py
│   └── orchestrator.py       # Sequences agents, threads context, handles callbacks
├── utils/
│   ├── __init__.py
│   └── helpers.py            # Shared utilities: sample loading, score formatting
├── sample_inputs/
│   ├── sample_jd.txt         # AI Programme Manager / Delivery Lead role
│   └── sample_profile.txt    # 15-year IT professional, DevOps/SRE → AI PM
├── .env.example
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/your-username/jobfit-intelligence.git
cd jobfit-intelligence
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
.venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

```env
ANTHROPIC_API_KEY=sk-ant-...
MODEL_NAME=claude-sonnet-4-6
```

Alternatively, enter your API key directly in the sidebar when the app is running.

### 5. Run the app

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## Usage

1. **Paste a job description** in the left text area (or click **Load Sample JD**)
2. **Paste your resume or profile** in the right text area (or click **Load Sample Profile**)
3. Click **Run Analysis**
4. Watch the six-agent pipeline run with live progress indicators
5. Explore results across six tabs:
   - **JD Analysis** — parsed requirements, skills, culture signals
   - **Profile Analysis** — your mapped experience and strengths
   - **Gap Analysis** — fit score with visual progress bar, matches, gaps, positioning
   - **Resume Bullets** — tailored, honest bullet points ready to use
   - **Interview Prep** — 12 questions with full STAR-framework answers
   - **Full Report** — downloadable markdown career intelligence report

---

## Example Output (Fit Score Display)

```
┌─────────────────────────────────────────┐
│          FIT SCORE: 74 / 100            │
│          ████████████████░░░░           │
│              Good Fit                   │
│                                         │
│  Top Strength: 15 years of technical    │
│  delivery, CPMAI certified, hands-on    │
│  agentic AI POC coordination.           │
│                                         │
│  Top Risk: Limited exposure as a        │
│  standalone PM (vs SRE Lead with PM     │
│  duties).                               │
└─────────────────────────────────────────┘
```

---

## Requirements

- Python 3.10+
- Anthropic API key ([get one here](https://console.anthropic.com/))
- ~£0.05–0.15 per full analysis (6 API calls at Sonnet pricing)

---

## Design Principles

- **Honest framing over overclaiming** — the Resume Optimizer is explicitly instructed never to fabricate or inflate experience
- **Context threading** — each agent receives all previous agent outputs, enabling increasingly specific and grounded analysis
- **Retry resilience** — all API calls have exponential backoff for rate limits and transient errors
- **Separation of concerns** — each agent is a standalone class with a single responsibility and a precise system prompt

---

## Note

This project was built to demonstrate **multi-agent AI orchestration for career intelligence** — a practical application of Claude's reasoning capabilities across a coordinated pipeline where each agent's output sharpens the next. It is not a job board, not an ATS, and not a CV generator. It is a thinking tool.

---

## License

MIT — see [LICENSE](LICENSE).
