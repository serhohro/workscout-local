import argparse
import hashlib
import json
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

# ============================================================
# 1. ЛОКАЛЬНІ НАЛАШТУВАННЯ (100% НА ВАШОМУ ПК)
# ============================================================
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "collected_jobs"

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen-coder-7b:latest"

PROFESSION_KEYWORDS = {
    "Data Analyst": "Data Analyst",
    "AI Data Analyst": "AI Data Analyst",
    "BI / Analytics Engineer": "Analytics Engineer",
    "Product Analyst": "Product Analyst",
    "Data Scientist": "Data Scientist",
    "Applied AI / GenAI": "KI",
    "Software Developer": "Softwareentwickler",
    "Webentwicklung": "Webentwickler",
    "Data Engineer": "Data Engineer",
    "DevOps": "DevOps",
    "Cloud Engineer": "Cloud Engineer",
    "Cyber Security": "IT-Sicherheit",
    "AI Engineer": "KI Ingenieur",
}

SKILL_LIST = [
    "python", "sql", "excel", "power bi", "tableau", "dbt", "etl", "elt",
    "data analysis", "data science", "machine learning", "llm", "rag", "ai",
    "java", "javascript", "typescript", "html", "css", "react", "angular", "vue",
    "node.js", "nodejs", "php", "wordpress", "git", "linux",
    "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ci/cd", "ollama",
    "agile", "scrum", "teamwork", "communication",
]


# ============================================================
# 2. КОЛЕКТОР ВАКАНСІЙ
# ============================================================
class LocalJobCollector:
    def __init__(self, timeout: int = 25):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        })

    @staticmethod
    def _clean_text(text: str) -> str:
        return re.sub(r"\s+", " ", text or "").strip()

    def _detect_job_type(self, text: str) -> str:
        t = text.lower()
        if "ausbildung" in t:
            return "Ausbildung"
        if "praktikum" in t or "internship" in t:
            return "Praktikum"
        if "teilzeit" in t or "part-time" in t:
            return "Teilzeit"
        if "vollzeit" in t or "full-time" in t or re.search(r"\bvz\b", t):
            return "Vollzeit"
        if "minijob" in t:
            return "Minijob"
        if "freelance" in t or "freiberuflich" in t:
            return "Freelance"
        return "Vollzeit / Teilzeit"

    def _extract_salary(self, text: str) -> str:
        patterns = [
            r"(\d{1,3}(?:[.,]\d{3})*)\s*[–-]\s*(\d{1,3}(?:[.,]\d{3})*)\s*[€$]",
            r"(?:ab|bis|ca\.?)\s*(\d{1,3}(?:[.,]\d{3})*)\s*[€$]",
            r"(\d{1,3}(?:[.,]\d{3})*)\s*[€$]\s*(?:pro Monat|im Monat|pro Jahr|im Jahr)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                groups = [g.strip() for g in match.groups()]
                if len(groups) >= 2:
                    return f"{groups[0]} - {groups[1]} €"
                return f"ab {groups[0]} €"
        return "Not specified"

    def _detect_languages(self, text: str) -> list[dict]:
        t = text.lower()
        found = []
        lang_patterns = {
            "deutsch": [r"\bdeutsch\b", r"\bgerman\b"],
            "english": [r"\benglish\b", r"\benglisch\b"],
            "ukrainian": [r"\bukrainisch\b", r"\bukrainian\b"],
            "russian": [r"\brussisch\b", r"\brussian\b"],
        }
        for lang, patterns in lang_patterns.items():
            for pattern in patterns:
                if re.search(pattern, t):
                    level = "B1"
                    if re.search(r"fließend|verhandlungssicher|fluent|native|muttersprache", t):
                        level = "C1"
                    elif re.search(r"gute kenntnisse|good knowledge|verhandlungssicher", t):
                        level = "B2"
                    elif re.search(r"grundkenntnisse|basic", t):
                        level = "A2"
                    found.append({"name": lang, "level": level})
                    break
        return found

    def _extract_skills(self, text: str) -> list[str]:
        t = text.lower()
        matched = []
        for skill in SKILL_LIST:
            pattern = r"(?<![a-z0-9+.#-])" + re.escape(skill) + r"(?![a-z0-9+.#-])"
            if re.search(pattern, t):
                matched.append(skill)
        return matched[:10]

    def _build_job(
        self,
        title: str,
        company: str,
        location: str,
        url: str,
        text: str,
        source: str,
    ) -> dict:
        clean_title = self._clean_text(title)[:140]
        clean_company = self._clean_text(company)[:90] or "Unknown"
        clean_text = self._clean_text(text)
        unique_seed = f"{clean_title.lower()}|{clean_company.lower()}|{url}"
        return {
            "id": hashlib.md5(unique_seed.encode("utf-8")).hexdigest()[:16],
            "title": clean_title,
            "company": clean_company,
            "location": self._clean_text(location)[:80] or "Not specified",
            "job_type": self._detect_job_type(clean_text),
            "salary": self._extract_salary(clean_text),
            "languages": self._detect_languages(clean_text),
            "skills": self._extract_skills(clean_text),
            "url": url,
            "source": source,
            "snippet": clean_text[:700],
        }

    def scrape_arbeitsagentur(self, keyword: str, location: str = "Hamburg") -> list[dict]:
        search_url = "https://www.arbeitsagentur.de/jobsuche/suche"
        jobs = []
        try:
            resp = self.session.get(
                search_url,
                params={"was": keyword, "wo": location},
                timeout=self.timeout,
            )
            resp.raise_for_status()
            soup = BeautifulSoup(resp.content, "html.parser")

            cards = soup.find_all(
                ["article", "div", "li"],
                class_=re.compile(r"card|job|result|offer|item|list-item", re.I),
            )
            stop_words = ("sortieren", "relevanz", "datum", "seite", "entfernung")

            for card in cards:
                title_elem = card.find(["h3", "h2", "a", "strong"])
                title = title_elem.get_text(" ", strip=True) if title_elem else ""
                if len(title) < 3 or any(w in title.lower() for w in stop_words):
                    continue

                company_elem = card.find(
                    ["span", "p", "div", "a"],
                    class_=re.compile(r"company|firma|betrieb|arbeitgeber|employer", re.I),
                )
                company = company_elem.get_text(" ", strip=True) if company_elem else "Unknown"

                loc_elem = card.find(
                    ["span", "p", "div"],
                    class_=re.compile(r"location|ort|stadt|place|wohnort", re.I),
                )
                loc_text = loc_elem.get_text(" ", strip=True) if loc_elem else location
                if not loc_text or "km" in loc_text.lower():
                    loc_text = location

                link_elem = card.find("a", href=True)
                href = link_elem["href"] if link_elem else "#"
                job_url = f"https://www.arbeitsagentur.de{href}" if href.startswith("/") else href

                jobs.append(
                    self._build_job(
                        title=title,
                        company=company,
                        location=loc_text,
                        url=job_url,
                        text=card.get_text(" ", strip=True),
                        source="arbeitsagentur",
                    )
                )
        except Exception as exc:
            print(f"[Arbeitsagentur] Error for '{keyword}' in '{location}': {exc}")
        return jobs

    def scrape_url(self, base_url: str, keyword: str = "", max_pages: int = 2) -> list[dict]:
        collected = []
        domain = urlparse(base_url).netloc or "website"
        kw_lower = keyword.strip().lower()

        for page in range(1, max_pages + 1):
            if page == 1:
                page_url = base_url
            elif "page=" in base_url:
                page_url = re.sub(r"page=\d+", f"page={page}", base_url)
            elif "?" in base_url:
                page_url = f"{base_url}&page={page}"
            else:
                page_url = f"{base_url}?page={page}"

            try:
                resp = self.session.get(page_url, timeout=self.timeout)
                resp.raise_for_status()
                soup = BeautifulSoup(resp.content, "html.parser")

                cards = soup.find_all(
                    class_=re.compile(r"job|offer|vacancy|position|listing|card|result", re.I)
                )
                if not cards:
                    cards = soup.find_all("article")

                for card in cards:
                    elem = card.find(["h3", "h2", "a", "strong"])
                    title = elem.get_text(" ", strip=True) if elem else ""
                    card_text = card.get_text(" ", strip=True)
                    if len(title) < 3:
                        continue
                    if kw_lower and kw_lower not in title.lower() and kw_lower not in card_text.lower():
                        continue

                    link = card.find("a", href=True)
                    href = link["href"] if link else "#"
                    job_url = urljoin(base_url, href) if href != "#" else "#"

                    collected.append(
                        self._build_job(
                            title=title,
                            company=domain,
                            location="Not specified",
                            url=job_url,
                            text=card_text,
                            source=domain,
                        )
                    )
                time.sleep(0.5)
            except Exception as exc:
                print(f"[URL {page_url}] Error: {exc}")

        return collected

    @staticmethod
    def deduplicate(jobs: list[dict]) -> list[dict]:
        seen = set()
        unique = []
        for job in jobs:
            key = (job["title"].lower(), job["company"].lower(), job["location"].lower())
            if key not in seen:
                seen.add(key)
                unique.append(job)
        return unique

    def save_for_anythingllm(self, jobs: list[dict], filename_prefix: str = "jobs") -> tuple[Path, Path]:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M")
        safe_prefix = re.sub(r"[^a-zA-Z0-9_-]+", "_", filename_prefix).strip("_") or "jobs"

        json_path = OUTPUT_DIR / f"{safe_prefix}_{stamp}.json"
        md_path = OUTPUT_DIR / f"{safe_prefix}_{stamp}.md"

        json_path.write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")

        lines = [
            f"# Collected Job Listings ({datetime.now().strftime('%Y-%m-%d %H:%M')})",
            f"Total unique jobs: {len(jobs)}",
            "",
        ]
        for i, job in enumerate(jobs, 1):
            langs = ", ".join(f"{item['name']} ({item['level']})" for item in job["languages"]) or "Not specified"
            skills = ", ".join(job["skills"]) or "Not specified"
            lines.extend([
                f"## {i}. {job['title']} — {job['company']}",
                f"- **Location:** {job['location']} | **Type:** {job['job_type']} | **Salary:** {job['salary']}",
                f"- **Languages:** {langs}",
                f"- **Detected Skills:** {skills}",
                f"- **Source:** {job['source']} | **URL:** {job['url']}",
                f"- **Summary:** {job['snippet']}",
                "",
            ])

        md_path.write_text("\n".join(lines), encoding="utf-8")
        return json_path, md_path

    def score_with_local_ollama(self, job: dict, resume_summary: str) -> str:
        prompt = (
            "Evaluate how well this job matches the candidate in English. "
            "Provide: Match Score (0-100%), Top Matches, Gaps/Risks, and a 1-sentence Verdict.\n\n"
            f"CANDIDATE SUMMARY:\n{resume_summary}\n\n"
            f"JOB LISTING:\nTitle: {job['title']}\nCompany: {job['company']}\n"
            f"Location: {job['location']}\nSkills: {', '.join(job['skills'])}\n"
            f"Snippet: {job['snippet']}"
        )
        payload = {
            "model": OLLAMA_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "")


# ============================================================
# 3. ЗАПУСК З ТЕРМІНАЛУ
# ============================================================
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local Job Collector for AnythingLLM + Ollama")
    parser.add_argument("--role", default="Data Analyst", help="Role key from PROFESSION_KEYWORDS or custom keyword")
    parser.add_argument("--location", default="Hamburg", help="City or region (default: Hamburg)")
    parser.add_argument("--url", default="", help="Optional custom job board URL to scrape")
    parser.add_argument("--keyword", default="", help="Optional filter keyword for custom URL")
    parser.add_argument("--pages", type=int, default=2, help="Max pages for custom URL")
    parser.add_argument("--score-top", type=int, default=0, help="Score top N jobs locally with Ollama")
    parser.add_argument("--resume-file", default="", help="Optional path to short resume/summary .txt/.md for scoring")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    collector = LocalJobCollector()

    query = PROFESSION_KEYWORDS.get(args.role, args.role)
    all_jobs: list[dict] = []

    if args.url:
        all_jobs.extend(collector.scrape_url(args.url, keyword=args.keyword or query, max_pages=args.pages))
    else:
        all_jobs.extend(collector.scrape_arbeitsagentur(query, location=args.location))

    unique_jobs = collector.deduplicate(all_jobs)
    prefix = f"{args.location}_{args.role}"
    json_path, md_path = collector.save_for_anythingllm(unique_jobs, filename_prefix=prefix)

    print(f"Saved {len(unique_jobs)} unique jobs:")
    print(f"- Markdown (for AnythingLLM RAG): {md_path}")
    print(f"- JSON: {json_path}")

    if args.score_top > 0 and unique_jobs:
        resume_text = "Data Analyst with AI/LLM knowledge, Python, SQL, and scripting skills."
        if args.resume_file:
            resume_path = Path(args.resume_file)
            if resume_path.exists():
                resume_text = resume_path.read_text(encoding="utf-8")[:2500]

        print(f"\nScoring top {min(args.score_top, len(unique_jobs))} jobs locally via {OLLAMA_MODEL}...")
        for idx, job in enumerate(unique_jobs[: args.score_top], 1):
            print(f"\n--- [{idx}] {job['title']} ({job['company']}) ---")
            try:
                evaluation = collector.score_with_local_ollama(job, resume_text)
                print(evaluation)
            except Exception as exc:
                print(f"Ollama scoring error: {exc}")


if __name__ == "__main__":
    main()