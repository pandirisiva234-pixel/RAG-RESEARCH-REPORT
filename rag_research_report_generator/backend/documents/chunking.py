import os
import re
import pandas as pd
from pypdf import PdfReader
from docx import Document as DocxDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pptx import Presentation
from openpyxl import load_workbook


class DocumentChunker:

    def extract_text_with_pages(self, file_path: str) -> list[dict]:
        """
        Returns a list of page dicts:
        [{"page_number": int, "text": str}, ...]
        All file types are normalised to this format.
        """
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".pdf":
            return self._extract_pdf_pages(file_path)
        elif ext == ".docx":
            return self._extract_docx_pages(file_path)
        elif ext == ".txt":
            return self._extract_txt_pages(file_path)
        elif ext == ".csv":
            return self._extract_csv_pages(file_path)
        elif ext == ".pptx":
            return self._extract_pptx_pages(file_path)
        elif ext == ".xlsx":
            return self._extract_xlsx_pages(file_path)
        else:
            raise Exception(f"Unsupported file type: {ext}")

    # ── Legacy method kept for backwards compatibility ─────────────────────
    def extract_text(self, file_path: str) -> str:
        pages = self.extract_text_with_pages(file_path)
        return "\n".join(p["text"] for p in pages)

    # ── Extractors ─────────────────────────────────────────────────────────

    def _extract_pdf_pages(self, file_path: str) -> list[dict]:
        reader = PdfReader(file_path)
        pages = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if text.strip():
                pages.append({"page_number": i + 1, "text": text})
        return pages

    def _extract_docx_pages(self, file_path: str) -> list[dict]:
        doc = DocxDocument(file_path)
        # Treat every 10 paragraphs as one logical "page"
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        pages = []
        chunk_size = 10
        for i in range(0, len(paragraphs), chunk_size):
            text = "\n".join(paragraphs[i:i + chunk_size])
            pages.append({"page_number": (i // chunk_size) + 1, "text": text})
        return pages

    def _extract_txt_pages(self, file_path: str) -> list[dict]:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        # Treat every 50 lines as one logical "page"
        pages = []
        chunk_size = 50
        for i in range(0, len(lines), chunk_size):
            text = "".join(lines[i:i + chunk_size]).strip()
            if text:
                pages.append({"page_number": (i // chunk_size) + 1, "text": text})
        return pages

    def _extract_csv_pages(self, file_path: str) -> list[dict]:
        df = pd.read_csv(file_path)
        # Treat every 100 rows as one logical "page"
        pages = []
        chunk_size = 100
        for i in range(0, len(df), chunk_size):
            text = df.iloc[i:i + chunk_size].to_string()
            pages.append({"page_number": (i // chunk_size) + 1, "text": text})
        return pages

    def _extract_pptx_pages(self, file_path: str) -> list[dict]:
        prs = Presentation(file_path)
        pages = []
        for i, slide in enumerate(prs.slides):
            text = "\n".join(
                shape.text for shape in slide.shapes
                if hasattr(shape, "text") and shape.text.strip()
            )
            if text.strip():
                pages.append({"page_number": i + 1, "text": text})
        return pages

    def _extract_xlsx_pages(self, file_path: str) -> list[dict]:
        wb = load_workbook(file_path, data_only=True)
        pages = []
        page_num = 1
        for sheet in wb.worksheets:
            rows = []
            for row in sheet.iter_rows(values_only=True):
                values = [str(c) for c in row if c is not None]
                if values:
                    rows.append(" ".join(values))
            if rows:
                pages.append({
                    "page_number": page_num,
                    "text": f"Sheet: {sheet.title}\n" + "\n".join(rows)
                })
                page_num += 1
        return pages

    # ── Chunker ────────────────────────────────────────────────────────────

    def chunk_pages(self, pages: list[dict], document_id: str, title: str) -> list[dict]:
        """
        Splits each page into smaller chunks.
        Returns list of chunk dicts with full metadata:
        {
          "text": str,
          "document_id": str,
          "page_number": int,
          "chunk_index": int,
          "title": str
        }
        """
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

        all_chunks = []
        chunk_index = 0

        for page in pages:
            sub_chunks = splitter.split_text(page["text"])
            for sub in sub_chunks:
                cleaned = self._clean(sub)
                if cleaned:
                    all_chunks.append({
                        "text": cleaned,
                        "document_id": str(document_id),
                        "page_number": page["page_number"],
                        "chunk_index": chunk_index,
                        "title": title,
                    })
                    chunk_index += 1

        return all_chunks

    # ── Legacy chunk_text (kept for backwards compatibility) ───────────────
    def chunk_text(self, text: str) -> list[str]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        return splitter.split_text(text)

    # ── Helpers ────────────────────────────────────────────────────────────

    def _clean(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text).strip()
        text = re.sub(r'[^\x20-\x7E\n]', '', text)
        return text