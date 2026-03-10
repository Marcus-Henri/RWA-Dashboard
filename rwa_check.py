import asyncio
import csv
from datetime import datetime
from crawl4ai import AsyncWebCrawler

async def main():
    # Focused targets for HK/APAC Institutional interest
    deep_links = [
        "https://www.ondo.finance/transparency",          # Focused on USDY/OUSG in HK
        "https://www.centrifuge.io/reports",             # Private credit focus
        "https://docs.maple.finance/security/audits",     # Institutional lending
        "https://www.hashkey.com/en-US/blog/rwa",         # HK-Licensed leader
        "https://www.securitize.io/platform/compliance"   # Global compliance gold standard
    ]

    csv_file = r"C:\Marcus-Henri\RWA Auditor\RWA_Audit_Log.csv"

    # Initialize CSV with HK-Specific headers
    with open(csv_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Scan Date", "Protocol", "SFC Compliance Hint", "HK Regulatory Link"])

    async with AsyncWebCrawler(verbose=True) as crawler:
        print(f"--- Running 2026 HK SFC Compliance Scan ---")
        
        for url in deep_links:
            result = await crawler.arun(url=url, bypass_cache=True, magic=True)
            sfc_status = "No HK-Specific Mention"
            reg_link = "Check Manual Hub"

            if result.success:
                content = result.markdown.lower()
                
                # 2026 HK Regulatory Keyword Hunt
                hk_keywords = ["sfc", "sfo", "hong kong", "mas", "type 1", "type 9", "professional investor"]
                if any(kw in content for kw in hk_keywords):
                    sfc_status = "⚠️ HK REGULATORY MENTION FOUND"
                
                # Sifting for 2026 Audit/Legal PDFs
                links = result.media.get('links', [])
                for link in links:
                    l_url = link.get('href', '').lower()
                    if any(x in l_url for x in ['audit', 'compliance', 'legal', 'sfc']):
                        reg_link = link.get('href')
                        break
                
                with open(csv_file, mode='a', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow([datetime.now().strftime("%Y-%m-%d"), url, sfc_status, reg_link])
                print(f"[+] Scanned HK Context for: {url}")

if __name__ == "__main__":
    asyncio.run(main())