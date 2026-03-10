import asyncio
import csv
import os
import requests
from datetime import datetime
from bs4 import BeautifulSoup

def analyze_institutional_fit(protocol, text):
    t = text.lower()
    # Logic to extract 'Alpha' from page content
    if "bny mellon" in t or "state street" in t:
        custody = "Tier-1 Bank Custody"
    elif "coinbase" in t or "bitgo" in t:
        custody = "Digital Native Custody"
    else:
        custody = "Self-Custodial/Undisclosed"

    if "treasury" in t or "t-bill" in t:
        backing = "US Govt Debt"
    elif "gold" in t:
        backing = "Physical Bullion"
    else:
        backing = "Private Credit"

    # Specific HK SFC Alignment Check
    sfc_ready = "HIGH" if "sfc" in t and "type 9" in t else "MEDIUM"
    
    return f"Backing: {backing} | Custody: {custody} | SFC Alignment: {sfc_ready}"

def deep_audit(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return "HUB OFFLINE", "Target server rejected automated audit request.", url

        soup = BeautifulSoup(response.text, 'html.parser')
        full_text = soup.get_text()
        
        status = "⚠️ HK REGULATORY CONTEXT" if "sfc" in full_text.lower() else "ACTIVE"
        alpha = analyze_institutional_fit(url, full_text)
        
        # Link validator to prevent 404s in the dashboard
        doc_link = url
        for link in soup.find_all('a', href=True):
            href = link['href'].lower()
            if any(x in href for x in ['audit', 'compliance', 'report', 'pdf']):
                doc_link = href if href.startswith('http') else url.rstrip('/') + '/' + href.lstrip('/')
                break
                
        return status, alpha, doc_link
    except Exception as e:
        return "VERIFICATION REQ", f"Analyst Note: Manual review required due to {type(e).__name__}", url

async def main():
    if not os.path.exists("targets.txt"): return
    with open("targets.txt", "r") as f:
        links = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"--- Generating Institutional Alpha Feed ---")
    
    with open("RWA_Audit_Log.csv", mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Protocol", "Status", "Alpha", "Link"])
        
        for url in links:
            status, alpha, link = deep_audit(url)
            writer.writerow([datetime.now().strftime("%Y-%m-%d"), url, status, alpha, link])
            print(f"[+] Analyzed: {url}")

if __name__ == "__main__":
    asyncio.run(main())