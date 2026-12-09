import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

url = (
    "https://www2.daad.de/deutschland/stipendium/"
    "datenbank/en/21148-scholarship-database/"
    "?status=3&origin=&subjectGrps=&daad="
    "&intention=1&q=&page=1&back=1"
)

response = requests.get(url, timeout=30)
response.raise_for_status()

print("HTTP Status:", response.status_code)

soup = BeautifulSoup(response.text, "html.parser")

text = soup.get_text(" ", strip=True)

count = re.search(r"(\d+)\s+Scholarship options", text)

if count:
    print("Reported scholarship options:", count.group(1))

content = soup.find("main") or soup.body

links = {}

for link in content.find_all("a", href=True):
    title = link.get_text(" ", strip=True)
    href = urljoin(response.url, link["href"])

    if title:
        links[href] = title

print("\nExtracted links:\n")

for href, title in links.items():
    print("Title:", title)
    print("URL:", href)
    print("-" * 50)

print("Total unique links:", len(links))