import os
import re
import requests
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from deep_translator import GoogleTranslator

#Env variables for BrowserStack credentials
BROWSERSTACK_USERNAME = os.environ.get("BROWSERSTACK_USERNAME", "your_username")
BROWSERSTACK_ACCESS_KEY = os.environ.get("BROWSERSTACK_ACCESS_KEY", "your_access_key")

URL = "https://hub-cloud.browserstack.com/wd/hub"

CAPABILITIES = [
    {"browserName": "Chrome", "browserVersion": "latest", "bstack:options": {"os": "Windows", "osVersion": "11"}},
    {"browserName": "Firefox", "browserVersion": "latest", "bstack:options": {"os": "Windows", "osVersion": "10"}},
    {"browserName": "Safari", "browserVersion": "latest", "bstack:options": {"os": "OS X", "osVersion": "Ventura"}},
    {"browserName": "chrome", "bstack:options": {"osVersion": "13.0", "deviceName": "Samsung Galaxy S23", "realMobile": "true"}},
    {"browserName": "safari", "bstack:options": {"osVersion": "16", "deviceName": "iPhone 14", "realMobile": "true"}}
]

def download_image(url, filename):
    os.makedirs("data/images", exist_ok=True)
    try:
        response = requests.get(url, stream=True)
        if response.status_code == 200:
            with open(os.path.join("data/images", filename), 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
    except Exception as e:
        print(f"Failed to download image {url}: {e}")

def run_scraper(caps=None, is_local=False):
    if is_local:
        driver = webdriver.Chrome()
    else:
        b_name = caps.get("browserName", "").lower()
        if "chrome" in b_name:
            options = webdriver.ChromeOptions()
        elif "firefox" in b_name:
            options = webdriver.FirefoxOptions()
        elif "safari" in b_name:
            options = webdriver.SafariOptions()
        else:
            options = webdriver.ChromeOptions()
            
        # Add credentials to bstack:options
        bstack_options = caps.get("bstack:options", {})
        bstack_options["userName"] = BROWSERSTACK_USERNAME
        bstack_options["accessKey"] = BROWSERSTACK_ACCESS_KEY
        
        for key, value in bstack_options.items():
            options.set_capability(f"bstack:{key}", value)
            
        driver = webdriver.Remote(command_executor=URL, options=options)

    try:
        driver.get("https://elpais.com/opinion/")
        
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article.c"))
        )

        articles = driver.find_elements(By.CSS_SELECTOR, "article.c")[:5]
        translated_headers = []
        translator = GoogleTranslator(source='es', target='en')

        for idx, article in enumerate(articles):
            # Use get_attribute("innerText") to bypass viewport visibility restrictions
            title_elems = article.find_elements(By.CSS_SELECTOR, "h2.c_t")
            title = title_elems[0].get_attribute("innerText").strip() if title_elems else "No Title"

            content_elems = article.find_elements(By.CSS_SELECTOR, "p.c_d")
            content = content_elems[0].get_attribute("innerText").strip() if content_elems else "No Content"

            img_elems = article.find_elements(By.CSS_SELECTOR, "img")
            img_url = img_elems[0].get_attribute("src") if img_elems else None

            with open(f"data/opinions.txt", "a", encoding="utf-8") as f:
                f.write(f"--- Article {idx+1} ---\n")
                f.write(f"Title (ES): {title}\n")
                f.write(f"Content (ES): {content}\n")

                if img_url:
                    download_image(img_url, f"article_{idx+1}.jpg")
                    f.write(f"Cover Image saved: article_{idx+1}.jpg")
                else:
                    f.write("No Cover Image available.")

                if title != "No Title":
                    translated_title = translator.translate(title)
                    translated_headers.append(translated_title)
                    f.write(f"Title (EN): {translated_title}\n")

        with open(f"data/repeated_words.txt", "a", encoding="utf-8") as f:
            f.write("\n--- Repeated Word Analysis ---\n")
            all_words = []
            for header in translated_headers:
                words = re.findall(r'\b\w+\b', header.lower())
                all_words.extend(words)

            word_counts = Counter(all_words)
            repeated_words = {word: count for word, count in word_counts.items() if count > 2}
            
            if repeated_words:
                for word, count in repeated_words.items():
                    f.write(f"'{word}': {count}\n")
            else:
                f.write("No words repeated more than twice across the translated headers.")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    print("========== RUNNING LOCALLY ==========")
    run_scraper(is_local=True)
    
    print("\n========== RUNNING ON BROWSERSTACK (5 THREADS) ==========")
    with ThreadPoolExecutor(max_workers=5) as executor:
        executor.map(run_scraper, CAPABILITIES)