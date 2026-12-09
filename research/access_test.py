import requests
from bs4 import BeautifulSoup

url = "https://www.boell.de/en/applying-scholarship"

try:
    response = requests.get(url, timeout=20)

    print("HTTP Status:", response.status_code)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    print("Page title:", soup.title.get_text(strip=True)
          if soup.title else "Not found")

    content = soup.find("main") or soup.body

    if content:
        text = content.get_text(separator=" ", strip=True)
        print("Extracted characters:", len(text))
        print("\nContent preview:")
        print(text[:3000])

    else:
        print("Content not found.")

except requests.RequestException as error:
    print("Access failed:", error)