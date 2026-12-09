import requests
from bs4 import BeautifulSoup
from pathlib import Path

url = (
    "https://www2.daad.de/deutschland/stipendium/"
    "datenbank/en/21148-scholarship-database/"
    "?status=&origin=&subjectGrps=&daad="
    "&intention=&q=&page=1&detail=50026200"
)

try:
    response = requests.get(url, timeout=30)

    print("HTTP Status:", response.status_code)
    print("Final URL:", response.url)

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    print("Page title:", soup.title.get_text(strip=True))

    content = soup.find("main") or soup.body
    text = content.get_text(separator="\n", strip=True)

    print("Extracted characters:", len(text))

    output = Path(__file__).parent / "daad_detail_50026200.txt"
    output.write_text(text, encoding="utf-8")

    print("Saved file:", output.name)

    print("\nScholarship content:\n")
    print(text[:15000])

except requests.RequestException as error:
    print("Access failed:", error)