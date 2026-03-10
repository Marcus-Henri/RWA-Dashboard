import asyncio
import csv
import os
import requests
from datetime import datetime
from bs4 import BeautifulSoup

def simple_scrape(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=8)
        
        if response.status_code != 200:
            return "HUB OFFLINE", url

        soup = BeautifulSoup(response.text, 'html.parser')
        text = soup.get_text().lower()
        
        hk_keywords = ["sfc", "sfo", "hong kong", "hkma", "type 1", "type 9", "professional investor"]
        status = "⚠️ HK CONTEXT FOUND" if any(kw in text for kw in hk_keywords) else "VERIFIED ACTIVE"
        
        # Check for direct PDF links
        doc_link = url
        for link in soup.find_all('a', href=True):
            href = link['href']
            if any(x in href.lower() for x in ['audit', 'compliance', 'report', 'pdf']):
                full_url = href if href.startswith('http') else url.rstrip('/') + '/' + href.lstrip('/')
                doc_link = full_url
                break
                    
        return status, doc_link
    except:
        return "MANUAL CHECK REQ", url

async def main():
    targets_file = "targets.txt"
    if not os.path.exists(targets_file):
        print("targets.txt not found!")
        return
    
    with open(targets_file, "r") as f:
        links = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"--- Running Institutional Audit ---")
    
    # Save to the Dashboard folder
    output_path = "RWA_Audit_Log.csv"
    
    with open(output_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Scan Date", "Protocol", "Status", "Link"])
        
        for url in links:
            status, link = simple_scrape(url)
            writer.writerow([datetime.now().strftime("%Y-%m-%d"), url, status, link])
            print(f"[+] Audited: {url}")

if __name__ == "__main__":
    asyncio.run(main())