import requests
from pathlib import Path

url = (
    "https://www.daad.de/deutschland/"
    "stipendium/datenbank/en/"
    "21148-scholarship-database.pdf"
)

try:
    response = requests.get(url, timeout=60)

    print("HTTP Status:", response.status_code)
    print("Content Type:", response.headers.get("Content-Type"))
    print("Final URL:", response.url)

    response.raise_for_status()

    if response.content.startswith(b"%PDF-"):

        file_path = Path(__file__).parent / "daad_scholarships.pdf"
        file_path.write_bytes(response.content)

        print("PDF download successful!")
        print("File size:", len(response.content), "bytes")
        print("Saved file:", file_path.name)

    else:
        print("Response is not a valid PDF file.")

except requests.RequestException as error:
    print("Download failed:", error)