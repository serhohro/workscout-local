# Automated Tech Job Search & Analysis Pipeline (Python + AnythingLLM + Ollama)
> **Author & Maintainer:** **Serhiy Hromyko** (`serhohro`)

A fully offline, privacy-first automated pipeline designed to search, evaluate, and report on technical job openings (Data Analyst, AI Data Analyst, Analytics Engineer, Python Developer, DevOps) in Hamburg. This system integrates the **Ollama** engine, **AnythingLLM** API, and local Python automation scripts to parse listings, generate structured markdown reports with direct links, and evaluate compatibility.

## 🌟 Key Features

- **100% Offline & Private:** Runs entirely on your local hardware. No external cloud APIs or data sharing required.
- **Automated Multi-Role Pipeline:** Batch execution (`search_all_tech_jobs.bat`) sequentially processes multiple tech tracks across predefined roles.
- **Local LLM Integration:** Powered by code-optimized models (`qwen-coder-7b:latest`) via AnythingLLM workspace (`moya-rabochaya-oblast`).
- **Rich Markdown Reporting:** Automatically generates detailed evaluation reports inside the `reports/` folder, complete with match scores, company addresses, direct job listing links, pros, cons, and tailored recommendations.
- **Configurable Limits:** Supports adjustable result limits (defaulting up to 8 job items per run) via command-line arguments.
- **Robust API Handling:** Configured with extended timeouts (600s) to ensure smooth local model generation without `Read timed out` errors.
- **Universal Local AI Platform & Custom Workflows:** Beyond job hunting, the system serves as a versatile personal AI assistant capable of document Q&A (RAG), coding assistance, creative writing, building custom AI agents, and configuring desktop assistant parameters.

## 📁 Repository Structure

```text
├── reports/                      # Automatically generated Markdown job evaluation reports
├── models/                       # Local GGUF models and Modelfile configurations
├── ollama/                       # Local Ollama engine binaries and blob storage
├── anythingllm/                  # AnythingLLM standalone UI and workspace data
├── auto_agent.py                 # Core Python script communicating with AnythingLLM API
├── test_jobspy.py                # Standalone diagnostic script for testing JobSpy API
└── search_all_tech_jobs.bat      # Master batch runner for full multi-role analysis
```

## 🚀 Quick Start Guide

📺 Video Demonstration: Watch how the pipeline works on [YouTube](https://youtu.be/tjVa1oLtWTs).

### Prerequisites
- Windows 10/11 (64-bit)
- Python 3.x installed
- Local Ollama server running with `qwen-coder-7b` loaded
- AnythingLLM running locally on `http://127.0.0.1:3001`

### Execution
Run the master batch file from the repository root to start the multi-stage pipeline:
```cmd
search_all_tech_jobs.bat
```

Alternatively, you can run the Python script manually for a specific role and limit via DOS (Command Prompt / PowerShell):
```cmd
python auto_agent.py --mode search --role "Data Analyst" --location "Hamburg" --limit 8
```

#### Manual Single Job Analysis (Clipboard Mode)
If you want to analyze a specific job listing directly from your clipboard:
1. Copy the text of any job posting in your browser (`Ctrl + C`).
2. Run the script in analyze mode via DOS:
```cmd
python auto_agent.py --mode analyze
```
*Verification:* Після виконання в папці `reports/` з'явиться файл звіту, де весь текст аналізу та відповіді моделі будуть сформовані виключно англійською мовою.

## 📊 Report Structure Example

Each generated report in `reports/` contains:
- **Company Address & Job Link:** Direct access and location details for each opening.
- **Match Score:** Percentage-based alignment with your profile.
- **Top Pros & Cons/Gaps:** Reputation, compensation highlights, and missing skills.
- **Actionable Recommendations:** Advice on tailoring resumes and application strategies.

---

# User Guide: Automated Tech Job Search & Analysis Pipeline

This guide explains how to use the automated local job search and analysis system for tech roles (Data Analyst, AI Data Analyst, Analytics Engineer, Python Developer, DevOps) in Hamburg.

## 🚀 Overview
The system runs via a Python script (`auto_agent.py`) that interacts with the AnythingLLM API and a local LLM (`qwen-coder-7b`) to evaluate job listings against your criteria, assign match scores, and save structured reports into the local `reports/` folder. Beyond job hunting, the underlying stack can be used for any custom AI tasks, such as document Q&A, coding support, or creative writing.

## 🛠️ Step-by-Step Usage

### 1. Configure the Environment
Ensure your local AnythingLLM instance is running and the workspace slug is correctly set to `moya-rabochaya-oblast` in your script configuration. The API timeout is configured to `600` seconds to ensure stable generation without timeouts.

### 2. Run the Automated Search
To start the pipeline for all target roles simultaneously, execute the batch script from the repository root:
- Double-click or run in your terminal: **`search_all_tech_jobs.bat`**

### 3. Review the Generated Reports
Once the script completes its execution steps [1/5] to [5/5], all generated evaluations are automatically saved as Markdown files in the `reports/` directory:
- `reports/jobs_Data_Analyst_YYYY-MM-DD.md`
- `reports/jobs_AI_Data_Analyst_YYYY-MM-DD.md`
- `reports/jobs_BI___Analytics_Engineer_YYYY-MM-DD.md`
- And other target roles.

### 4. Preparing Applications & Cover Letters
1. Open the reports inside the `reports/` folder to check the **Match Score** and **Recommendations** for each job listing.
2. Select a target position with a high match score.
3. Use the recommendations provided in the report to tailor your resume and request a custom cover letter.

---

# System Overview: Automated Local Job Search & Analysis Pipeline

## 1. Who is this program for?
This development is tailored specifically for **IT professionals (Data Analyst, AI Data Analyst, Analytics Engineer, Python Developer, DevOps)** actively seeking employment in Europe (specifically in the Hamburg region, Germany). It is ideal for those who want to automate routine job market monitoring, avoid burnout from browsing hundreds of listings manually, and receive an objective analysis of each vacancy based on their personal professional skills and resume. Additionally, because the platform is powered by AnythingLLM and Ollama, it serves any user wanting a private, versatile local AI assistant for general tasks, coding, file analysis, agent creation, and custom workspace management.

---

## 2. What the program does (Key Capabilities)
- **Automated Multi-Role Search:** Utilizing a batch script (`search_all_tech_jobs.bat`) and an orchestrator (`auto_agent.py`), the system sequentially searches across 5 key technical tracks.
- **Local Artificial Intelligence Integration:** Connection to a local large language model (`qwen-coder-7b:latest`) via the AnythingLLM API ensures data privacy without transmitting your resume or results to cloud services.
- **In-Depth Job Analysis:** For every discovered position, the AI automatically calculates a *Match Score*, highlights *Top Pros*, pinpoints potential risks or *Top Cons/Gaps*, and generates clear recommendations for application and resume tailoring.
- **Structured Reporting:** Automatically creates and updates detailed reports in Markdown format inside the local `reports/` folder for subsequent review or use when preparing cover letters.
- **Universal Tasks & Custom AI Workflows:** Beyond job hunting, the system can be adapted for any custom AI tasks, such as:
  - **Document Q&A (RAG):** Upload PDFs, notes, or books to query their contents securely offline.
  - **Coding Support & Debugging:** Write, optimize, and troubleshoot code locally.
  - **Creative & Business Writing:** Generate emails, articles, and text content.
  - **Custom AI Agents:** Build specialized agents with access to specific knowledge bases and system instructions.
  - **Desktop Assistant Settings ("Настройки помощника на рабочем столе"):** Manage interface parameters, system prompts, active LLM models, and shortcuts to tailor your private workspace directly on your computer.

---

## 3. Innovations and Technical Features of This Development
- **100% Local Stack & Privacy:** Complete isolation of the processing workflow through local deployment via AnythingLLM and Ollama.
- **Robust API Timeout Handling:** Extending the API timeout limit to 600 seconds ensures that even complex or lengthy job descriptions are successfully processed by the local model on standard hardware without `Read timed out` errors.
- **Modular Batch Architecture:** Clear division into execution stages (`[1/5]` to `[5/5]`) allows flexible task monitoring in the terminal and ensures full autonomy of the process from start to finish.

## 🛡️ License & Attributions
This project utilizes the following open-source and proprietary tools:
- **Ollama** (Engine) — Licensed under the [MIT License](https://github.com/ollama/ollama/blob/main/LICENSE).
- **AnythingLLM** (API & RAG Architecture) — Developed by **Mintplex Labs Inc.**
- **Qwen-Coder** (LLM Weights) — Developed by **Alibaba Cloud** under the Apache 2.0 / Qwen Research License.
