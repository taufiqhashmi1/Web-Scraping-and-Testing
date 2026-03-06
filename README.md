# El País Scraper and Cross-Browser Tester

This project automates the extraction of articles from the Opinion section of the Spanish news outlet, El País. It scrapes the title, content, and cover images of the first five articles, translates the titles to English using `deep-translator`, performs a word frequency analysis on the translated headers, and executes cross-browser testing using BrowserStack.

## Prerequisites

Ensure you have Python installed. Install the required dependencies using pip:

```bash
pip install selenium deep-translator requests browserstack-sdk

```

## Configuration

The script uses the BrowserStack SDK for cross-browser testing. You must set your BrowserStack credentials as environment variables and configure the `browserstack.yml` file before running the script.

**1. Environment Variables (.env or system environment):**

```bash
BROWSERSTACK_USERNAME="your_username"
BROWSERSTACK_ACCESS_KEY="your_access_key"

```

**2. browserstack.yml:**
Create this file in the root directory to define the parallel test environments:

```yaml
userName: ${BROWSERSTACK_USERNAME}
accessKey: ${BROWSERSTACK_ACCESS_KEY}
platforms:
  - os: Windows
    osVersion: 11
    browserName: Chrome
    browserVersion: latest
  - os: Windows
    osVersion: 10
    browserName: Firefox
    browserVersion: latest
  - os: OS X
    osVersion: Ventura
    browserName: Safari
    browserVersion: latest
  - deviceName: Samsung Galaxy S23
    osVersion: 13.0
    browserName: Chrome
    realMobile: true
  - deviceName: iPhone 14
    osVersion: 16
    browserName: Safari
    realMobile: true
browserstackLocal: false
buildName: El Pais SDK Build
projectName: El Pais Web Scraping Project

```

## Approach & Features

1. **Scraping**: Uses Selenium WebDriver to navigate to `https://elpais.com/opinion/`, wait for the articles to load, and extract the `innerText` of the title and content to bypass viewport visibility restrictions.
2. **Image Downloading**: Uses the `requests` library to stream and save article cover images locally.
3. **Translation**: Uses `deep-translator` (GoogleTranslator) to translate the extracted Spanish titles into English.
4. **Text Analysis**: Uses regular expressions and the `collections.Counter` module to identify and tally words repeated more than twice across all translated headers.
5. **Execution Flow**: Uses the BrowserStack SDK (`browserstack-sdk` CLI) to automatically intercept the WebDriver initialization and spawn parallel remote sessions based entirely on the `browserstack.yml` file, eliminating the need for manual threading.
6. **Thread-Safe Data Handling**: Uses `driver.session_id` to generate unique filenames for each parallel thread, preventing file overwrite collisions during simultaneous execution.
7. **Test Status Reporting**: Uses `driver.execute_script('browserstack_executor: ...')` to explicitly mark the session status as "Passed" or "Failed" directly on the BrowserStack Automate dashboard.
8. **BrowserStack Environments**:
* Windows 11 / Chrome
* Windows 10 / Firefox
* OS X Ventura / Safari
* Samsung Galaxy S23 / Chrome (Mobile)
* iPhone 14 / Safari (Mobile)



## Usage

Run the script from the root directory using the BrowserStack SDK wrapper:

```bash
browserstack-sdk python Web.py

```

## Output

The script generates a `data/` directory containing thread-specific outputs:

* `data/opinions_[session_id].txt`: Contains the original Spanish titles, Spanish content, image save status, and the translated English titles for that specific environment run.
* `data/repeated_words_[session_id].txt`: Contains the analysis of translated headers, listing any word repeated more than twice and its exact count for that specific environment run.
* `data/images/`: A subdirectory containing the downloaded cover images saved uniquely as `article_1_[session_id].jpg`, `article_2_[session_id].jpg`, etc.