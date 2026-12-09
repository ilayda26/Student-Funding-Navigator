import requests
from bs4 import BeautifulSoup

sources = {
    "DAAD": "https://www2.daad.de/deutschland/stipendium/datenbank/en/21148-scholarship-database/",

    "Konrad Adenauer Foundation": "https://www.kas.de/en/web/begabtenfoerderung-und-kultur/international-talent-development",

    "Friedrich Ebert Foundation": "https://www.fes.de/studienfoerderung/information-in-english",

    "Friedrich Naumann Foundation": "https://www.freiheit.org/scholarships-foreign-students-non-eu-countries-1",

    "Rosa Luxemburg Foundation": "https://www.rosalux.de/en/foundation/studienwerk/scholarships/study-scholarship"
}

for name, url in sources.items():

    print("\n" + "=" * 60)
    print("Source:", name)

    try:
        response = requests.get(url, timeout=20)

        print("HTTP Status:", response.status_code)
        print("Final URL:", response.url)

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.get_text(strip=True) if soup.title else "Not found"
        print("Page title:", title)

        content = soup.find("main") or soup.body

        if content:
            text = content.get_text(separator=" ", strip=True)

            print("Extracted characters:", len(text))
            print("\nContent preview:")
            print(text[:2000])

        else:
            print("Content not found.")

    except requests.RequestException as error:
        print("Access failed:", error)