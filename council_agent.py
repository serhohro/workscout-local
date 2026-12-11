import os
import sys
import requests
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

try:
    from job_collector import JobScraper
except ImportError:
    JobScraper = None

load_dotenv()

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen-coder-7b:latest" # Перевірте, чи є у вас така модель в ollama list

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)


def ask_ollama(prompt: str, system_prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "stream": False,
    }
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=300)
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "")
    except Exception as e:
        return f"Ollama Error: {e}"


def ask_gemini(prompt: str, system_prompt: str) -> str:
    if not GEMINI_API_KEY:
        return "Помилка: GEMINI_API_KEY не знайдено в .env"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": prompt}]}]
    }
    try:
        resp = requests.post(url, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"Gemini Error: {e}"


def ask_auditor(prompt: str, system_prompt: str) -> str:
    if not OPENROUTER_API_KEY:
        return "Аудитор недоступний (немає OPENROUTER_API_KEY)."
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "anthropic/claude-3.5-sonnet",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=60)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Auditor Error: {e}"


def run_council(query: str, context: str = "", is_job: bool = False, provider: str = "ollama") -> str:
    """
    Головна функція. 
    provider: "ollama" (тільки локально) або "full" (Ollama + Gemini + Claude).
    """
    
    # Якщо обрано тільки Ollama (для швидкості або якщо немає ключів)
    if provider == "ollama":
        print("  [1/1] Використовуємо тільки Ollama...")
        prompt = f"Question: {query}\nProvide a comprehensive answer."
        sys_prompt = "You are a helpful AI assistant."
        return ask_ollama(prompt, sys_prompt)

    # Повний цикл Ради (Ollama + Gemini + Claude)
    print("  [1/4] Локальні моделі обговорюють...")
    if is_job:
        prompt_a = f"Context: {context}\nJob: {query}\nHighlight the BEST matches. Be encouraging."
        prompt_b = f"Context: {context}\nJob: {query}\nHighlight the GAPS and RISKS. Be critical."
        sys_a = "You are an optimistic recruiter."
        sys_b = "You are a strict technical auditor."
    else:
        prompt_a = f"Question: {query}\nProvide a comprehensive, creative answer."
        prompt_b = f"Question: {query}\nProvide a critical analysis of potential flaws or missing parts."
        sys_a = "You are a creative problem solver."
        sys_b = "You are a critical thinker who finds flaws."

    response_a = ask_ollama(prompt_a, sys_a)
    response_b = ask_ollama(prompt_b, sys_b)

    print("  [2/4] Gemini (Chairman) синтезує...")
    if is_job:
        chairman_prompt = f"""
You are the Chairman. Two AI models analyzed a job.
MODEL A (Optimist): {response_a}
MODEL B (Critic): {response_b}
RESUME: {context}
JOB: {query}
Write a final, balanced Markdown report with Match Score, Strengths, Risks, Verdict.
"""
    else:
        chairman_prompt = f"""
You are the Chairman. Two AI models answered a question.
MODEL A (Creative): {response_a}
MODEL B (Critical): {response_b}
QUESTION: {query}
Write a final, comprehensive Markdown answer that combines the best of both.
"""
    draft_report = ask_gemini(chairman_prompt, "You are a balanced, objective advisor.")

    print("  [3/4] Аудитор перевіряє...")
    auditor_prompt = f"""
You are an independent Auditor. The Chairman wrote this answer:
{draft_report}
The original question was:
{query}
Check for hallucinations or missed critical points.
If the answer is excellent, reply "AUDIT PASSED".
If there are issues, provide a corrected version.
"""
    final_report = ask_auditor(auditor_prompt, "You are a meticulous fact-checker.")

    if "AUDIT PASSED" in final_report or "Error" in final_report or "недоступний" in final_report:
        return draft_report
    return final_report


# --- CLI частина (залишається як була) ---
def main():
    if len(sys.argv) < 2:
        print("Використання:")
        print("  job: python council_agent.py --mode job --role 'Data Analyst' --location 'Hamburg'")
        print("  ask: python council_agent.py --mode ask --query 'Ваше питання'")
        return

    mode = "ask"
    query = ""
    role = "Data Analyst"
    location = "Hamburg"

    for i in range(1, len(sys.argv)):
        if sys.argv[i] == "--mode" and i + 1 < len(sys.argv):
            mode = sys.argv[i + 1]
        elif sys.argv[i] == "--query" and i + 1 < len(sys.argv):
            query = sys.argv[i + 1]
        elif sys.argv[i] == "--role" and i + 1 < len(sys.argv):
            role = sys.argv[i + 1]
        elif sys.argv[i] == "--location" and i + 1 < len(sys.argv):
            location = sys.argv[i + 1]

    if mode == "job":
        # ... (код для режиму job залишається без змін)
        pass # Я залишив заглушку, щоб ви не копіювали багато, але ви можете залишити свій оригінальний код тут
    elif mode == "ask":
        if not query:
            print("Помилка: для режиму 'ask' потрібно вказати --query 'Ваше питання'")
            return
        print(f"🏛️  Режим ПИТАННЯ: {query}")
        final_answer = run_council(query, provider="full") # Використовуємо повну Раду
        today = datetime.now().strftime("%Y-%m-%d_%H-%M")
        filename = REPORTS_DIR / f"council_qa_{today}.md"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"# Питання: {query}\n\n{final_answer}\n")
        print(f"\n✅ Відповідь збережено: {filename}")
        print("\n--- Відповідь Ради ---")
        print(final_answer)

if __name__ == "__main__":
    main()