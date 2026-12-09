import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

url = (
    "https://www2.daad.de/deutschland/"
    "stipendium/datenbank/en/21148-scholarship-database/"
)

response = requests.get(url, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("HTTP Status:", response.status_code)

content = soup.find("main") or soup.body
print("\nScholarship database links:\n")

links = {}

for link in content.find_all("a", href=True):

    title = link.get_text(" ", strip=True)
    href = urljoin(response.url, link["href"])

    if title:
        links[href] = title

for href, title in links.items():
    print("Title:", title)
    print("URL:", href)
    print("-" * 50)

print("\nTotal unique links found:", len(links))
