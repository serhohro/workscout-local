from jobspy import scrape_jobs
import pandas as pd

try:
    jobs = scrape_jobs(
        site_name=["indeed", "linkedin"],
        search_term="Data Analyst",
        location="Hamburg, Germany",
        results_wanted=10,
        hours_old=72,
        country_indeed="Germany"
    )
    print(f"Успішно зібрано вакансій: {len(jobs)}")
    
    if not jobs.empty:
        # Зберігаємо у файл CSV у тій самій папці
        jobs.to_csv("hamburg_jobs.csv", index=False, encoding="utf-8-sig")
        print("Результати успішно збережено у файл 'hamburg_jobs.csv'")
        
        print(jobs[["site", "title", "company", "location"]].head())
except Exception as e:
    print(f"Сталася помилка при пошуку: {e}")