import os
import requests
import uuid
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)

class ScraperError(Exception):
    """Custom exception for scraper errors."""
    pass


class ElPaisScraper:
    """
    Scrapes articles from the El Pais Opinion section.
    """

    BASE_URL = "https://elpais.com"
    OPINION_URL = "https://elpais.com/opinion/"

    def __init__(self, driver: webdriver.Remote):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 15)

    # ---------------------------------------------------
    # NAVIGATION
    # ---------------------------------------------------

    def navigate_to_opinion(self):
        """Navigates to the Opinion section of El Pais."""
        try:
            self.driver.get(self.OPINION_URL)

            # Handle cookie banner (if present)
            try:
                cookie_btn = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button"))
                )
                cookie_btn.click()
            except TimeoutException:
                pass

        except Exception as e:
            raise ScraperError(f"Failed to navigate to Opinion section: {e}")

    # ---------------------------------------------------
    # GET ARTICLES (SAFE VERSION)
    # ---------------------------------------------------

    def get_articles(self, limit: int = 5) -> List[Dict[str, str]]:
        """
        Fetches the first `limit` articles from the opinion section.
        Returns a list of dictionaries with title, content, image_url, and url.
        """

        articles_data = []

        try:
            # Wait until links are visible (stronger than presence)
            self.wait.until(
                EC.visibility_of_all_elements_located(
                    (By.CSS_SELECTOR, "article h2 > a")
                )
            )

            elements = self.driver.find_elements(By.CSS_SELECTOR, "article h2 > a")

            # Extract URLs immediately (DO NOT reuse WebElements later)
            article_links = []
            for el in elements[:limit]:
                try:
                    href = el.get_attribute("href")
                    if href:
                        article_links.append(href)
                except StaleElementReferenceException:
                    continue  # Skip unstable element safely

            # Now scrape each article using stored URLs
            for link in article_links:
                data = self._scrape_article_details(link)
                if data:
                    articles_data.append(data)

        except Exception as e:
            raise ScraperError(f"Error fetching articles: {e}")

        return articles_data

    # ---------------------------------------------------
    # SCRAPE SINGLE ARTICLE (WITH RETRY)
    # ---------------------------------------------------

    def _scrape_article_details(self, url: str, retries: int = 2) -> Optional[Dict[str, str]]:
        """
        Scrapes title, content, image from a single article page.
        Retries on stale element errors.
        """

        attempt = 0

        while attempt <= retries:
            try:
                self.driver.get(url)

                # Wait for title to be visible
                title_element = self.wait.until(
                    EC.visibility_of_element_located((By.CSS_SELECTOR, "h1"))
                )

                title = title_element.text.strip()
                if not title:
                    return None

                # Wait for article body
                self.wait.until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "div[data-dtm-region='articulo_cuerpo']")
                    )
                )

                content_elements = self.driver.find_elements(
                    By.CSS_SELECTOR,
                    "div[data-dtm-region='articulo_cuerpo'] p",
                )

                content = "\n".join(
                    [el.text.strip() for el in content_elements if el.text.strip()]
                )

                # Extract main image
                image_url = ""
                try:
                    img_element = self.driver.find_element(
                        By.CSS_SELECTOR, "article img"
                    )
                    image_url = (
                        img_element.get_attribute("src")
                        or img_element.get_attribute("data-src")
                    )
                except NoSuchElementException:
                    pass

                return {
                    "title": title,
                    "content": content,
                    "image_url": image_url,
                    "url": url,
                }

            except StaleElementReferenceException:
                attempt += 1
                if attempt > retries:
                    print(f"Failed after retries due to stale element: {url}")
                    return None

            except Exception as e:
                print(f"Failed to scrape article {url}: {e}")
                return None

        return None

    # ---------------------------------------------------
    # IMAGE SAVING
    # ---------------------------------------------------

    def save_image(self, image_url: str, save_dir: str = "images") -> Optional[str]:
        """
        Downloads an image and saves it locally.
        Returns file path if successful.
        """

        if not image_url:
            return None

        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        try:
            response = requests.get(image_url, stream=True, timeout=10)

            if response.status_code == 200:
                filename = f"{uuid.uuid4()}.jpg"
                filepath = os.path.join(save_dir, filename)

                with open(filepath, "wb") as f:
                    for chunk in response.iter_content(1024):
                        f.write(chunk)

                return filepath

        except Exception as e:
            print(f"Failed to save image from {image_url}: {e}")

        return None
