import os
import argparse
import sys
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict

from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

from scraper import ElPaisScraper
from translator import TranslatorService
from analyzer import TextAnalyzer

class Runner:
    def __init__(self, use_browserstack: bool = False, num_threads: int = 1):
        self.use_browserstack = use_browserstack
        self.num_threads = num_threads
        self.translator = TranslatorService()
        self.analyzer = TextAnalyzer()

    def _get_driver(self, thread_name: str = "Main") -> webdriver.Remote:
        """Initializes and returns a Selenium WebDriver instance."""
        if self.use_browserstack:
            # BrowserStack configuration
            bs_user = os.getenv("BROWSERSTACK_USERNAME")
            bs_key = os.getenv("BROWSERSTACK_ACCESS_KEY")
            
            if not bs_user or not bs_key:
                raise ValueError("BrowserStack credentials not found in environment.")

            desired_cap = {
                'bstack:options': {
                    'os': 'Windows',
                    'osVersion': '11',
                    'sessionName': f'ElPais-Scraper-{thread_name}',
                    'projectName': 'BrowserStack Assignment',
                    'buildName': 'Build-1.0',
                    'userName': bs_user,
                    'accessKey': bs_key
                },
                'browserName': 'Chrome',
                'browserVersion': 'latest'
            }
            
            # BrowserStack Hub URL
            hub_url = 'https://hub-cloud.browserstack.com/wd/hub'
            
            options = webdriver.ChromeOptions()
            for key, value in desired_cap.items():
                options.set_capability(key, value)
            
            return webdriver.Remote(command_executor=hub_url, options=options)
        else:
            # Local Chrome configuration
            chrome_options = Options()
            chrome_options.add_argument("--headless") # Run headless for speed
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--no-sandbox")
            service = Service(ChromeDriverManager().install())
            return webdriver.Chrome(service=service, options=chrome_options)

    def process_scraping_task(self, thread_id: int) -> List[Dict[str, str]]:
        """Worker function for scraping."""
        print(f"[Thread-{thread_id}] Starting scraper...")
        driver = None
        articles = []
        try:
            driver = self._get_driver(thread_name=f"Worker-{thread_id}")
            scraper = ElPaisScraper(driver)
            scraper.navigate_to_opinion()
            articles = scraper.get_articles(limit=5)
            
            # Save images locally
            for article in articles:
                if article.get('image_url'):
                    local_path = scraper.save_image(article['image_url'])
                    article['local_image_path'] = local_path
                    print(f"[Thread-{thread_id}] Saved image for '{article['title'][:30]}...'")
                    
        except Exception as e:
            print(f"[Thread-{thread_id}] Error: {e}")
        finally:
            if driver:
                driver.quit()
        
        return articles

    def run(self):
        """Main orchestration method."""
        print(f"Starting execution with {self.num_threads} threads (BrowserStack={self.use_browserstack})...")
        
        all_articles = []
        
        # 1. Parallel Scraping
        with ThreadPoolExecutor(max_workers=self.num_threads) as executor:
            futures = [executor.submit(self.process_scraping_task, i) for i in range(self.num_threads)]
            
            for future in as_completed(futures):
                results = future.result()
                all_articles.extend(results)

        print(f"\nScraped {len(all_articles)} total articles across all threads.")
        
        if not all_articles:
            print("No articles scraped. Exiting.")
            sys.exit(1)

        # 2. Translation
        print("\nTranslating headers...")
        translated_titles = []
        for article in all_articles:
            original_title = article.get('title', '')
            translated = self.translator.translate_text(original_title)
            article['translated_title'] = translated
            translated_titles.append(translated)
            print(f"Original: {original_title} -> Translated: {translated}")

        # 3. Analysis
        print("\nAnalyzing word frequency...")
        clean_titles = [title for title in translated_titles if title]
        word_counts = self.analyzer.analyze_headers(clean_titles)
        report = self.analyzer.format_report(word_counts)
        print("\n" + report)
        
        # 4. Save results (mock simple JSON output)
        with open('results.json', 'w') as f:
            json.dump(all_articles, f, indent=2)
        print("\nResults saved to results.json")

def main():
    parser = argparse.ArgumentParser(description="El Pais Scraper & Analyzer")
    parser.add_argument("--browserstack", action="store_true", help="Run on BrowserStack")
    parser.add_argument("--parallel", type=int, default=1, help="Number of parallel threads")
    args = parser.parse_args()
    
    # Load dotenv if local
    if not args.browserstack:
        from dotenv import load_dotenv
        load_dotenv()

    runner = Runner(use_browserstack=args.browserstack, num_threads=args.parallel)
    runner.run()

if __name__ == "__main__":
    main()
