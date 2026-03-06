import os
import re
import requests
from collections import Counter
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from deep_translator import GoogleTranslator

def download_image(url, filename):
    os.makedirs("data/images", exist_ok=True)
    try:
        response = requests.get(url, stream=True)
        if response.status_code == 200:
            with open(os.path.join("data/images", filename), 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
    except Exception:
        pass

def run_scraper():
    # The BrowserStack SDK intercepts this call and routes it to their grid
    driver = webdriver.Chrome()
    run_id = driver.session_id if driver.session_id else "local_run"
    
    try:
        driver.get("https://elpais.com/opinion/")
        
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article.c"))
        )

        articles = driver.find_elements(By.CSS_SELECTOR, "article.c")[:5]
        translated_headers = []
        translator = GoogleTranslator(source='es', target='en')

        os.makedirs("data", exist_ok=True)
        opinions_file = f"data/opinions_{run_id}.txt"
        repeated_words_file = f"data/repeated_words_{run_id}.txt"

        for idx, article in enumerate(articles):
            title_elems = article.find_elements(By.CSS_SELECTOR, "h2.c_t")
            title = title_elems[0].get_attribute("innerText").strip() if title_elems else "No Title"

            content_elems = article.find_elements(By.CSS_SELECTOR, "p.c_d")
            content = content_elems[0].get_attribute("innerText").strip() if content_elems else "No Content"

            img_elems = article.find_elements(By.CSS_SELECTOR, "img")
            img_url = img_elems[0].get_attribute("src") if img_elems else None

            with open(opinions_file, "a", encoding="utf-8") as f:
                f.write(f"--- Article {idx+1} ---\n")
                f.write(f"Title (ES): {title}\n")
                f.write(f"Content (ES): {content}\n")

                if img_url:
                    img_filename = f"article_{idx+1}_{run_id}.jpg"
                    download_image(img_url, img_filename)
                    f.write(f"Cover Image saved: {img_filename}\n")
                else:
                    f.write("No Cover Image available.\n")

                if title != "No Title":
                    translated_title = translator.translate(title)
                    translated_headers.append(translated_title)
                    f.write(f"Title (EN): {translated_title}\n")

        with open(repeated_words_file, "a", encoding="utf-8") as f:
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
                f.write("No words repeated more than twice across the translated headers.\n")

        # Mark the session as PASSED on BrowserStack
        driver.execute_script('browserstack_executor: {"action": "setSessionStatus", "arguments": {"status":"passed", "reason": "Scraping and translation completed successfully"}}')

    except Exception as e:
        print(f"An error occurred: {e}")
        # Mark the session as FAILED on BrowserStack
        error_msg = str(e).replace('"', "'") # Escape quotes for JSON
        driver.execute_script(f'browserstack_executor: {{"action": "setSessionStatus", "arguments": {{"status":"failed", "reason": "Exception: {error_msg}"}}}}')
        
    finally:
        driver.quit()
        
if __name__ == "__main__":
    run_scraper()