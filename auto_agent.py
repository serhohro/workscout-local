import argparse
import os
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from jobspy import scrape_jobs

# Налаштування для AnythingLLM
ANYTHINGLLM_BASE_URL = "http://127.0.0.1:3001/api/v1"
WORKSPACE_SLUG = "moya-rabochaya-oblast"  
API_KEY = "P5DAS6K-1SYM6JV-Q5SJ661-MN7QVKN"  

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

def save_report(role: str, content: str):
    """Створює папку 'reports' та додає результати аналізу у файл."""
    today = datetime.now().strftime("%Y-%m-%d")
    safe_role = role.replace(' ', '_').replace('/', '_')
    filename = f"{REPORTS_DIR}/jobs_{safe_role}_{today}.md"
    
    with open(filename, "a", encoding="utf-8") as f:
        f.write(content + "\n\n" + "="*50 + "\n\n")
    print(f"📁 Report saved: {filename}")

def ask_anythingllm(prompt: str) -> str:
    """Надсилає запит на аналіз вакансії до воркспейсу AnythingLLM."""
    url = f"{ANYTHINGLLM_BASE_URL}/workspace/{WORKSPACE_SLUG}/chat"
    payload = {
        "message": prompt,
        "mode": "chat"
    }
    
    try:
        response = requests.post(url, json=payload, headers=HEADERS, timeout=600)
        if response.status_code != 200:
            return f"API Error ({response.status_code}): {response.text}"
        data = response.json()
        return data.get("textResponse", "Failed to get response.")
    except Exception as e:
        return f"Connection error to AnythingLLM: {e}"

class JobScraper:
    def scrape_arbeitsagentur(self, keyword: str, location: str = 'Hamburg', limit: int = 3):
        """Парсить офіційні вакансії з Arbeitsagentur"""
        print(f"🌐 Searching jobs on Arbeitsagentur for '{keyword}' in '{location}'...")
        jobs = []
        try:
            search_url = f"https://www.arbeitsagentur.de/jobsuche/suche?was={keyword}&wo={location}"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            response = requests.get(search_url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                links = soup.find_all('a', href=True)
                seen_urls = set()
                
                for link in links:
                    href = link.get('href', '')
                    if '/jobsuche/jobdetail/' in href or 'jobsuche' in href:
                        url = f"https://www.arbeitsagentur.de{href}" if href.startswith('/') else href
                        if url in seen_urls:
                            continue
                        seen_urls.add(url)
                        
                        title = link.text.strip()
                        if not title or len(title) < 3 or any(w in title.lower() for w in ['suche', 'anmelden', 'cookie', 'filter']):
                            continue
                        
                        company = 'Arbeitsagentur Employer'
                        parent = link.find_parent(['article', 'div', 'li'])
                        if parent:
                            comp_elem = parent.find(['span', 'p', 'div', 'a'], class_=lambda c: c and any(k in c.lower() for k in ['company', 'firma', 'betrieb', 'arbeitgeber']))
                            if comp_elem:
                                text = comp_elem.text.strip()
                                if text and len(text) < 60:
                                    company = text
                        
                        jobs.append({
                            'title': title,
                            'company': company,
                            'address': f"{location}, Germany",
                            'link': url,
                            'snippet': f"Official German Employment Agency listing for {keyword}.",
                            'source': 'Arbeitsagentur'
                        })
                        
                        if len(jobs) >= limit:
                            break
        except Exception as e:
            print(f"⚠️ Error parsing Arbeitsagentur: {e}")
        return jobs

    def scrape_jobs(self, keyword: str, location: str = 'Hamburg', limit: int = 3, sites: list = None):
        """Збирає вакансії через JobSpy та Arbeitsagentur"""
        if sites is None:
            sites = ["indeed", "glassdoor", "arbeitsagentur"]
            
        all_jobs = []
        
        for site in sites:
            if site in ["indeed", "glassdoor", "linkedin"]:
                print(f"🌐 Searching jobs on '{site}' for '{keyword}' in '{location}'...")
                try:
                    df_jobs = scrape_jobs(
                        site_name=[site],
                        search_term=keyword,
                        location=f"{location}, Germany",
                        results_wanted=limit,
                        hours_old=168,
                        country_indeed="Germany"
                    )
                    
                    if not df_jobs.empty:
                        for _, row in df_jobs.iterrows():
                            title = row.get('title', 'No Title')
                            company = row.get('company', 'Unknown Company')
                            link = row.get('job_url', '#')
                            snippet = row.get('description', 'No description available.')
                            
                            all_jobs.append({
                                'title': title,
                                'company': company if company else 'Unknown Company',
                                'address': f"{location}, Germany",
                                'link': link if link else '#',
                                'snippet': str(snippet)[:400] if snippet else 'No description available.',
                                'source': site.capitalize()
                            })
                except Exception as e:
                    print(f"⚠️ Error scraping {site}: {e}")
            elif site == "arbeitsagentur":
                aa_jobs = self.scrape_arbeitsagentur(keyword, location, limit)
                all_jobs.extend(aa_jobs)

        return all_jobs[:limit * len(sites)]

def mode_auto_search(role: str, location: str, limit: int = 3, sites: list = None):
    """Збирає вакансії та надсилає їх на аналіз в AnythingLLM СУВОРО англійською."""
    print("=" * 51)
    print("  JOB SEARCH AND ANALYSIS PIPELINE")
    print("=" * 51)
    print(f"\n🔍 Searching jobs for '{role}' in '{location}'...")
    
    scraper = JobScraper()
    jobs = scraper.scrape_jobs(role, location, limit, sites)
    
    if not jobs:
        print("ℹ️ No jobs found.")
        return

    # Обмежуємо загальну кількість вакансій до заданого ліміту (наприклад, 3 на роль)
    jobs = jobs[:limit]

    for index, job in enumerate(jobs, 1):
        print(f"\n[{index}/{len(jobs)}] Analyzing via AnythingLLM: {job['title']} ({job['company']})...")
        
        prompt = (
            f"CRITICAL INSTRUCTION: First, translate the entire job description snippet below into fluent English. "
            f"Then, analyze the translated description and evaluate compatibility with my resume strictly in English.\n\n"
            f"Title: {job['title']}\n"
            f"Company: {job['company']}\n"
            f"Source: {job.get('source', 'Web')}\n"
            f"Link: {job.get('link', 'Not specified')}\n"
            f"Description Snippet (translate and analyze): {job['snippet']}"
        )
        
        result = ask_anythingllm(prompt)
        print(f"\n--- {job['title']} ---")
        print(result)
        print("-" * 40)
        
        report_text = (
            f"### {job['title']} ({job['company']}) [{job.get('source', 'Web')}]\n\n"
            f"**Location:** {job.get('address', 'Germany')}\n"
            f"**Link:** [Go to job posting]({job.get('link', '#')})\n\n"
            f"{result}"
        )
        save_report(role, report_text)
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated job search and analysis agent")
    parser.add_argument("--role", type=str, required=True, help="Target job role")
    parser.add_argument("--location", type=str, default="Hamburg", help="Search location")
    parser.add_argument("--limit", type=int, default=3, help="Number of results per site")
    parser.add_argument("--sites", nargs='+', default=["indeed", "glassdoor", "arbeitsagentur"], help="Platforms to search")
    
    args = parser.parse_args()
    mode_auto_search(args.role, args.location, limit=args.limit, sites=args.sites)