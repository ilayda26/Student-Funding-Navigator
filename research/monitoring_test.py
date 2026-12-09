import requests
from bs4 import BeautifulSoup
from pathlib import Path
import hashlib
import difflib

url = "https://www.boell.de/en/applying-scholarship"

response = requests.get(url, timeout=20)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")
content = soup.find("main") or soup.body

current_text = content.get_text(separator=" ", strip=True)

if not current_text:
    raise ValueError("No content extracted.")

snapshot_file = Path(__file__).parent / "boell_snapshot.txt"


def generate_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


if snapshot_file.exists():

    previous_text = snapshot_file.read_text(encoding="utf-8")

    previous_hash = generate_hash(previous_text)
    current_hash = generate_hash(current_text)

    if previous_hash == current_hash:
        print("No changes detected.")

    else:
        print("Changes detected!")
        print("Administrative review required.")

        differences = difflib.ndiff(
            previous_text.split(),
            current_text.split()
        )

        print("\nDetected differences:")

        for word in differences:
            if word.startswith("- "):
                print("Removed:", word[2:])
            elif word.startswith("+ "):
                print("Added:", word[2:])

else:
    snapshot_file.write_text(current_text, encoding="utf-8")
    print("First snapshot successfully saved.")

print("Monitoring check completed.")