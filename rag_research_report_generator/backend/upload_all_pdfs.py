import os
import requests

PDF_FOLDER  = "./pdfs"
UPLOAD_URL  = "http://localhost:8000/api/documents/upload/"

def clean_title(filename: str) -> str:
    name = os.path.splitext(filename)[0]
    return name.replace("_", " ").replace("-", " ").strip()

def upload_pdfs(folder: str, url: str) -> None:
    pdf_files = [f for f in os.listdir(folder) if f.lower().endswith(".pdf")]

    if not pdf_files:
        print(f"No PDF files found in '{folder}'")
        return

    print(f"Found {len(pdf_files)} PDF(s) in '{folder}'\n")
    print("=" * 60)

    success, failed = [], []

    for i, filename in enumerate(sorted(pdf_files), start=1):
        filepath = os.path.join(folder, filename)
        title    = clean_title(filename)

        print(f"[{i}/{len(pdf_files)}] Uploading: {filename}")
        print(f"           Title   : {title}")

        try:
            with open(filepath, "rb") as f:
                response = requests.post(
                    url,
                    data={"title": title},
                    files={"file": (filename, f, "application/pdf")},
                    timeout=300,
                )

            if response.status_code == 201:
                data = response.json()
                print(f"           ✅ Done  — {data.get('chunks_created', '?')} chunks, "
                      f"{data.get('pages_processed', '?')} pages")
                success.append(filename)
            else:
                print(f"           ❌ Failed — HTTP {response.status_code}: {response.text[:200]}")
                failed.append(filename)

        except requests.exceptions.ConnectionError:
            print("           ❌ Cannot connect. Is the Django server running?")
            failed.append(filename)
        except Exception as e:
            print(f"           ❌ Error: {e}")
            failed.append(filename)

        print()

    print("=" * 60)
    print(f"✅ Uploaded : {len(success)}/{len(pdf_files)}")
    if failed:
        print(f"❌ Failed   : {len(failed)}/{len(pdf_files)}")
        for f in failed:
            print(f"   • {f}")

if __name__ == "__main__":
    upload_pdfs(PDF_FOLDER, UPLOAD_URL)