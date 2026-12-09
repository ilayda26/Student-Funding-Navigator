import requests
from bs4 import BeautifulSoup

url = "https://www.boell.de/en/applying-scholarship"

response = requests.get(url, timeout=20)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

content = soup.find("main") or soup.body
text = content.get_text(separator=" ", strip=True)

start_marker = 'Application for a international "graduate scholarship"'
end_marker = 'Application for a international "PhD scholarship"'

start = text.find(start_marker)

if start != -1:
    end = text.find(end_marker, start + len(start_marker))

    if end != -1:
        scholarship_text = text[start:end]

        print("Extraction successful!")
        print("\nMaster's Scholarship Information:\n")
        print(scholarship_text)

    else:
        print("End of scholarship section not found.")
else:
    print("Scholarship section not found.")