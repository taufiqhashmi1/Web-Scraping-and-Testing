# El País Scraper and Cross-Browser Tester

This project automates the extraction of articles from the Opinion section of the Spanish news outlet, El País. It scrapes the title, content, and cover images of the first five articles, translates the titles to English using `deep-translator`, performs a word frequency analysis on the translated headers, and executes cross-browser testing using BrowserStack.

## Prerequisites

Ensure you have Python installed. Install the required dependencies using pip:

```bash
pip install selenium deep-translator requests

```

## Configuration

The script uses BrowserStack for cross-browser testing. You must set your BrowserStack credentials as environment variables before running the script.

**.env :**

```bash
BROWSERSTACK_USERNAME="your_username"
BROWSERSTACK_ACCESS_KEY="your_access_key"

```

## Approach & Features

1. **Scraping**: Uses Selenium WebDriver to navigate to `https://elpais.com/opinion/`, wait for the articles to load, and extract the `innerText` of the title and content to bypass viewport visibility restrictions.
2. **Image Downloading**: Uses the `requests` library to stream and save article cover images locally.
3. **Translation**: Uses `deep-translator` (GoogleTranslator) to translate the extracted Spanish titles into English.
4. **Text Analysis**: Uses regular expressions and the `collections.Counter` module to identify and tally words repeated more than twice across all translated headers.
5. **Execution Flow**:
* Cleans up existing output files.
* Runs locally on a local Chrome browser instance to verify functionality.
* Executes 5 parallel threads using `concurrent.futures.ThreadPoolExecutor` to run the script remotely on BrowserStack.


6. **BrowserStack Environments**:
* Windows 11 / Chrome
* Windows 10 / Firefox
* OS X Ventura / Safari
* Samsung Galaxy S23 / Chrome (Mobile)
* iPhone 14 / Safari (Mobile)



## Usage

Run the script from the root directory:

```bash
python Web.py
```

## Output

The script generates a `data/` directory containing the following outputs:

* `data/opinions.txt`: Contains the original Spanish titles, Spanish content, image save status, and the translated English titles.
* `data/repeated_words.txt`: Contains the analysis of translated headers, listing any word repeated more than twice and its exact count.
* `data/images/`: A subdirectory containing the downloaded cover images saved as `article_1.jpg`, `article_2.jpg`, etc.
