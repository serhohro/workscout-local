# Automated Tech Job Search & Analysis Pipeline (Python + AnythingLLM + Ollama)

> **Author & Maintainer:** **Serhiy Hromyko** (`serhohro`)

> **Demos:** [Pipeline Overview](https://youtu.be/tjVa1oLtWTs) · [v1.1.0 Council Mode & Web UI](https://youtu.be/7GvQQnDiSIo)

A fully offline, privacy-first automated pipeline for searching, evaluating, and reporting on technical job openings (*Data Analyst*, *AI Data Analyst*, *Analytics Engineer*, *Python Developer*, *DevOps*) in Hamburg, paired with a general-purpose local AI Q&A and council workflow. The stack integrates the **Ollama** engine, **AnythingLLM** API, local Python automation scripts, and optional web/CLI council components (`index.html`, `server.py`, `council_agent.py`, `start_council_web.bat`) to parse job listings, generate structured Markdown reports with direct links, evaluate role compatibility, and answer open-ended technical or research questions locally.

## Operating Modes

- **Mode 1 — Job Search & Evaluation:** Run multi-role batch searches across `[1/5]` to `[5/5]` (`search_all_tech_jobs.bat` or `auto_agent.py --mode search --role "Data Analyst" --location "Hamburg" --limit 8`) or evaluate a single job posting from the clipboard (`auto_agent.py --mode analyze`). Reports are saved in `reports/` (`jobs_<Role>_YYYY-MM-DD.md`) with match scores, company addresses, direct job links, pros/cons/gaps, and application recommendations.
- **Mode 2 — Free AI Q&A / Council:** Ask open-ended questions beyond job hunting using the local **Ollama** (`qwen-coder-7b:latest`) and **AnythingLLM** (`moya-rabochaya-oblast`) stack — including code explanations and debugging, agent architecture discussions, idea checks, translation, writing, document Q&A (RAG), custom agents, and desktop assistant settings — via AnythingLLM or the optional council UI/CLI (`start_council_web.bat`, `server.py`, `council_agent.py --mode ask --query "..."`).

## Key Features

- **100% Offline & Private:** Runs locally on your hardware with no external cloud API calls or data sharing required.
- **Dual Workflow Support:** Covers both automated vacancy screening/scoring and general local AI Q&A or multi-perspective council queries.
- **Automated Multi-Role Pipeline:** Batch execution (`search_all_tech_jobs.bat`) sequentially processes target tech roles across stages `[1/5]` to `[5/5]`.
- **Optional Council Web & CLI Stack:** Supports interactive querying through `index.html`, `server.py`, and `council_agent.py` where present in the workspace.
- **Local LLM Integration:** Uses code-capable local models (`qwen-coder-7b:latest`) through the AnythingLLM workspace (`moya-rabochaya-oblast`).
- **Rich Markdown Reporting:** Saves detailed job evaluations to `reports/`, including match scores, company addresses, direct job links, pros, cons/gaps, and actionable application tips.
- **Configurable Limits & Timeouts:** Supports custom result counts (defaulting up to 8 listings per search run) and a `600`-second API timeout to prevent `Read timed out` errors during local generation.
- **Universal Local AI Workspace:** Handles document Q&A (RAG), coding assistance, writing, custom AI agents, and desktop assistant configuration.

## Repository Structure

```text
├── reports/                      # Automatically generated Markdown job evaluation reports
├── screenshots/                  # UI and workflow screenshots
├── models/                       # Local GGUF models and Modelfile configurations
├── ollama/                       # Local Ollama engine binaries and blob storage
├── anythingllm/                  # Local AnythingLLM UI and workspace data
├── index.html                    # Interactive web UI (when using the web council view)
├── server.py                     # FastAPI backend for council/Q&A requests (when present)
├── council_agent.py              # CLI council orchestration script (when present)
├── auto_agent.py                 # Core Python script communicating with AnythingLLM API
├── test_jobspy.py                # Standalone diagnostic script for testing JobSpy job scraping
├── start_council_web.bat         # One-click launcher for web council mode (when present)
└── search_all_tech_jobs.bat      # Master batch runner for multi-role job analysis
```

## Quick Start Guide

- **Pipeline Overview:** Watch how the pipeline works on [YouTube](https://youtu.be/tjVa1oLtWTs).
- **v1.1.0 Council Mode & Web UI:** Watch the release walkthrough on [YouTube](https://youtu.be/7GvQQnDiSIo).

### Prerequisites

- Windows 10/11 (64-bit)
- Python 3.x installed
- Local Ollama server running with `qwen-coder-7b:latest` loaded
- AnythingLLM running locally on `http://127.0.0.1:3001` with workspace slug `moya-rabochaya-oblast`

### Execution

#### 1. Full Multi-Role Job Search Pipeline (Mode 1)

Run the master batch file from the repository root to search and evaluate openings across all configured roles:

```cmd
search_all_tech_jobs.bat
```

Or run a single role search manually via Command Prompt / PowerShell:

```cmd
python auto_agent.py --mode search --role "Data Analyst" --location "Hamburg" --limit 8
```

#### 2. Single Job Analysis from Clipboard (Mode 1)

1. Copy the text of a job posting in your browser (`Ctrl + C`).
2. Run `auto_agent.py` in `analyze` mode:

```cmd
python auto_agent.py --mode analyze
```

#### 3. Free AI Q&A / Council Mode (Mode 2)

- **Web / CLI Council (if `server.py` and `council_agent.py` are in your repo):** Start the web interface with `start_council_web.bat` (or run `python server.py`) and enter any general question, code problem, or evaluation prompt — not just job postings. You can also run CLI prompts via `python council_agent.py --mode ask --query "..."`.
- **AnythingLLM Workspace & Custom Workflows:** Use workspace `moya-rabochaya-oblast` in AnythingLLM for document RAG, coding help, writing, custom AI agents, and desktop assistant settings.

#### 4. Diagnostic JobSpy Check

Verify job board scraping independently before running a full batch:

```cmd
python test_jobspy.py
```

## Report Structure Example

Each generated report in `reports/` contains:

- **Company Address & Job Link:** Location details and direct link to the listing.
- **Match Score:** Percentage alignment with your profile and criteria.
- **Top Pros & Cons/Gaps:** Key strengths, compensation/role notes, and skill or requirement gaps.
- **Actionable Recommendations:** Guidance on resume tailoring and application strategy.

## User Guide

### 1. Configure the Environment

Make sure Ollama and AnythingLLM are running locally and the workspace slug is set to `moya-rabochaya-oblast`. The API timeout is set to `600` seconds so longer prompts complete reliably on local hardware.

### 2. Choose Your Mode

- **Job search & evaluation:** Run `search_all_tech_jobs.bat` to process stages `[1/5]` through `[5/5]`, or use `auto_agent.py --mode analyze` on copied job text.
- **Free AI Q&A / Council:** Use the council interface (`index.html` + `server.py` / `council_agent.py`, if present) or your AnythingLLM workspace for non-job questions such as code review, system/agent design, document Q&A (RAG), text drafting, custom agents, and desktop assistant settings.

### 3. Review Generated Reports

After a batch or analysis run finishes, Markdown reports are saved in `reports/`:

- `reports/jobs_Data_Analyst_YYYY-MM-DD.md`
- `reports/jobs_AI_Data_Analyst_YYYY-MM-DD.md`
- `reports/jobs_BI___Analytics_Engineer_YYYY-MM-DD.md`
- Additional role-specific report files as configured.

### 4. Prepare Applications & Follow-Ups

1. Review **Match Score**, **Top Pros**, and **Top Cons/Gaps** in the generated report.
2. Shortlist roles that fit your target role and experience level.
3. Apply the **Actionable Recommendations** to tailor your CV and draft a targeted cover letter.

## System Overview

### Target Audience

Built for **IT professionals (*Data Analyst*, *AI Data Analyst*, *Analytics Engineer*, *Python Developer*, *DevOps*)** targeting roles in Europe — particularly around Hamburg — who want structured, local vacancy evaluation without manual screening fatigue, as well as anyone wanting a private local AI workspace for general Q&A, RAG over documents, coding support, writing, custom agents, and desktop assistant settings.

### Core Workflows & Capabilities

- **Multi-Role Job Orchestration:** `search_all_tech_jobs.bat` and `auto_agent.py` automate searching, scoring, and Markdown reporting across target technical roles.
- **Free AI Q&A & Council Routing:** Supports open-ended questions beyond job search — code explanations, debugging, architecture/agent design, idea validation, translation, and writing — via the local LLM stack and optional council scripts (`index.html`, `server.py`, `council_agent.py`).
- **Local Privacy & Resilience:** Running `qwen-coder-7b:latest` locally via AnythingLLM keeps data on-device, while `600`-second timeouts and staged batch steps (`[1/5]` to `[5/5]`) improve stability on longer tasks.
- **General Local AI Tasks:** Supports document Q&A (RAG), coding assistance, creative and business writing, custom AI agents, and desktop assistant settings.

## License & Attributions

This project uses the following open-source and proprietary tools:

- **Ollama** (Engine) — Licensed under the [MIT License](https://github.com/ollama/ollama/blob/main/LICENSE).
- **AnythingLLM** (API & RAG Architecture) — Developed by **Mintplex Labs Inc.**
- **Qwen-Coder** (LLM Weights) — Developed by **Alibaba Cloud** under the Apache 2.0 / Qwen Research License.
