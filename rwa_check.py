import asyncio
import csv
import os
import requests
from datetime import datetime
from bs4 import BeautifulSoup

# Function to handle scraping without heavy dependencies
def simple_scrape(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        # Request the page content
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            text = soup.get_text().lower()
            
            # 2026 HK Regulatory Keyword Hunt
            hk_keywords = ["sfc", "sfo", "hong kong", "hkma", "type 1", "type 9", "professional investor"]
            sfc_status = "⚠️ HK REGULATORY CONTEXT FOUND" if any(kw in text for kw in hk_keywords) else "Awaiting 2026 Update"
            
            # Search for the first relevant document link
            reg_link = url
            for link in soup.find_all('a', href=True):
                href = link['href'].lower()
                if any(x in href for x in ['audit', 'compliance', 'legal', 'pdf', 'transparency']):
                    # Ensure the link is a full URL
                    if link['href'].startswith('http'):
                        reg_link = link['href']
                    else:
                        base = url.split('//')[-1].split('/')[0]
                        protocol = url.split('//')[0]
                        reg_link = f"{protocol}//{base}/{link['href'].lstrip('/')}"
                    break
                    
            return sfc_status, reg_link
    except Exception as e:
        return f"Scan Failed: {str(e)[:20]}", url
    
    return "No Data Found", url

async def main():
    targets_file = "targets.txt"
    csv_file = "RWA_Audit_Log.csv"

    # 1. Load targets from targets.txt
    if not os.path.exists(targets_file):
        print(f"Error: {targets_file} not found.")
        return
    
    with open(targets_file, "r") as f:
        deep_links = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"--- Launching Global 50 RWA Audit (Direct Mode) ---")
    
    # 2. Write to CSV
    with open(csv_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Scan Date", "Protocol", "SFC Compliance Hint", "HK Regulatory Link"])
        
        for url in deep_links:
            status, link = simple_scrape(url)
            writer.writerow([datetime.now().strftime("%Y-%m-%d"), url, status, link])
            print(f"[+] Scanned: {url}")

    print(f"--- Scan Complete. CSV Updated ---")

if __name__ == "__main__":
    asyncio.run(main())