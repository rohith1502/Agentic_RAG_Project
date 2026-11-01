"""
Document Parsing and Content Extraction Module
Part of "Agentic RAG with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments"

Provides robust document parsing for:
- PDF (.pdf) via pypdf
- Word (.docx, .doc) via python-docx
- Plain Text (.txt) with multi-encoding detection
- Markdown (.md)
- Tabular CSV (.csv)

Includes temporal date detection, semantic chunking with source tracking,
and seamless ingestion into the Temporal Knowledge Graph & ChromaDB memory pipeline.
"""

import io
import os
import re
import csv
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import pypdf
import docx


def detect_dates_in_text(text: str, fallback_date: Optional[str] = None) -> str:
    """
    Scans text for explicit date patterns (ISO, American, Year, etc.)
    and returns a standardized YYYY-MM-DD timestamp.
    """
    # Pattern 1: ISO dates (e.g. 2024-05-20 or 2026/02/01)
    iso_match = re.search(r"\b(20\d{2})[-/](0[1-9]|1[0-2])[-/](0[1-9]|[12]\d|3[01])\b", text)
    if iso_match:
        y, m, d = iso_match.group(1), iso_match.group(2), iso_match.group(3)
        return f"{y}-{m}-{d}"

    # Pattern 2: Textual dates (e.g. "January 15, 2024", "15 Jan 2024", "Jan 2024")
    months = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
        "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12",
        "january": "01", "february": "02", "march": "03", "april": "04", "june": "06",
        "july": "07", "august": "08", "september": "09", "october": "10", "november": "11", "december": "12"
    }
    month_pattern = r"\b(" + "|".join(months.keys()) + r")\s+([0-3]?\d)(?:st|nd|rd|th)?,?\s+(20\d{2})\b"
    text_date_match = re.search(month_pattern, text, re.IGNORECASE)
    if text_date_match:
        m_str, d_str, y_str = text_date_match.group(1).lower(), text_date_match.group(2), text_date_match.group(3)
        m_num = months.get(m_str, "01")
        d_num = f"{int(d_str):02d}"
        return f"{y_str}-{m_num}-{d_num}"

    # Pattern 3: Year only (e.g. "in 2024", "effective 2026")
    year_match = re.search(r"\b(20[12]\d)\b", text)
    if year_match:
        return f"{year_match.group(1)}-01-01"

    if fallback_date and str(fallback_date).strip():
        return str(fallback_date).strip()

    return datetime.now().strftime("%Y-%m-%d")


class DocumentParser:
    """
    Universal Document Parser for enterprise multi-format files.
    Supports in-memory file buffers (e.g. Streamlit UploadedFile) or local disk paths.
    """

    @staticmethod
    def parse(file_data: Union[bytes, io.BytesIO, str], filename: str) -> Dict[str, Any]:
        """
        Parses document based on extension and returns structured representation:
        {
            "filename": str,
            "extension": str,
            "size_bytes": int,
            "text": str,
            "pages_or_sections": List[Dict[str, Any]],
            "metadata": Dict[str, Any]
        }
        """
        ext = os.path.splitext(filename)[1].lower()
        
        # Read raw bytes if string path
        if isinstance(file_data, str):
            with open(file_data, "rb") as f:
                raw_bytes = f.read()
        elif isinstance(file_data, io.BytesIO):
            raw_bytes = file_data.getvalue()
        elif isinstance(file_data, bytes):
            raw_bytes = file_data
        elif hasattr(file_data, "read"):
            raw_bytes = file_data.read()
            if hasattr(file_data, "seek"):
                file_data.seek(0)
        else:
            raise ValueError(f"Unsupported file_data type: {type(file_data)}")

        file_size = len(raw_bytes)

        if ext == ".pdf":
            return DocumentParser._parse_pdf(raw_bytes, filename, file_size)
        elif ext in (".docx", ".doc"):
            return DocumentParser._parse_docx(raw_bytes, filename, file_size)
        elif ext in (".txt", ".log"):
            return DocumentParser._parse_text(raw_bytes, filename, file_size)
        elif ext == ".md":
            return DocumentParser._parse_markdown(raw_bytes, filename, file_size)
        elif ext == ".csv":
            return DocumentParser._parse_csv(raw_bytes, filename, file_size)
        else:
            # Fallback to plain text decoding
            return DocumentParser._parse_text(raw_bytes, filename, file_size)

    @staticmethod
    def _parse_pdf(raw_bytes: bytes, filename: str, file_size: int) -> Dict[str, Any]:
        """Extract text from PDF pages using pypdf."""
        stream = io.BytesIO(raw_bytes)
        reader = pypdf.PdfReader(stream)
        pages_content = []
        full_text_list = []

        for idx, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            page_text = page_text.strip()
            if page_text:
                pages_content.append({
                    "page_number": idx + 1,
                    "text": page_text,
                })
                full_text_list.append(f"--- Page {idx + 1} ---\n{page_text}")

        combined_text = "\n\n".join(full_text_list)
        return {
            "filename": filename,
            "extension": ".pdf",
            "size_bytes": file_size,
            "page_count": len(reader.pages),
            "text": combined_text,
            "pages_or_sections": pages_content,
            "metadata": {"total_pages": len(reader.pages)},
        }

    @staticmethod
    def _parse_docx(raw_bytes: bytes, filename: str, file_size: int) -> Dict[str, Any]:
        """Extract paragraphs and tables from DOCX using python-docx."""
        stream = io.BytesIO(raw_bytes)
        try:
            doc = docx.Document(stream)
            sections_content = []
            text_blocks = []

            current_heading = "Document Header"
            current_section_texts = []

            for para in doc.paragraphs:
                p_text = para.text.strip()
                if not p_text:
                    continue

                # Check if paragraph is heading
                if para.style and para.style.name and "Heading" in para.style.name:
                    if current_section_texts:
                        sections_content.append({
                            "section": current_heading,
                            "text": "\n".join(current_section_texts),
                        })
                        current_section_texts = []
                    current_heading = p_text

                current_section_texts.append(p_text)
                text_blocks.append(p_text)

            # Process tables if any
            for t_idx, table in enumerate(doc.tables):
                table_rows = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_rows.append(" | ".join(row_data))
                if table_rows:
                    t_str = f"[Table {t_idx + 1}]\n" + "\n".join(table_rows)
                    current_section_texts.append(t_str)
                    text_blocks.append(t_str)

            if current_section_texts:
                sections_content.append({
                    "section": current_heading,
                    "text": "\n".join(current_section_texts),
                })

            combined_text = "\n\n".join(text_blocks)
            return {
                "filename": filename,
                "extension": ".docx",
                "size_bytes": file_size,
                "text": combined_text,
                "pages_or_sections": sections_content,
                "metadata": {"paragraph_count": len(doc.paragraphs), "table_count": len(doc.tables)},
            }
        except Exception:
            # Fallback for plain binary or legacy .doc
            return DocumentParser._parse_text(raw_bytes, filename, file_size)

    @staticmethod
    def _parse_text(raw_bytes: bytes, filename: str, file_size: int) -> Dict[str, Any]:
        """Extract text with multi-encoding fallback."""
        text = ""
        for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1252", "utf-16"):
            try:
                text = raw_bytes.decode(encoding).strip()
                break
            except Exception:
                continue

        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        sections = [{"section": f"Paragraph {i+1}", "text": p} for i, p in enumerate(paragraphs)]

        return {
            "filename": filename,
            "extension": ".txt",
            "size_bytes": file_size,
            "text": text,
            "pages_or_sections": sections,
            "metadata": {"paragraph_count": len(paragraphs)},
        }

    @staticmethod
    def _parse_markdown(raw_bytes: bytes, filename: str, file_size: int) -> Dict[str, Any]:
        """Extract markdown text and structured header sections."""
        parsed = DocumentParser._parse_text(raw_bytes, filename, file_size)
        parsed["extension"] = ".md"

        # Split by markdown headers (#, ##, ###)
        sections = []
        raw_text = parsed["text"]
        header_splits = re.split(r"(?m)^(?=#{1,3}\s+)", raw_text)

        for idx, block in enumerate(header_splits):
            block = block.strip()
            if not block:
                continue
            lines = block.split("\n")
            first_line = lines[0].strip()
            sec_title = first_line.lstrip("#").strip() if first_line.startswith("#") else f"Section {idx+1}"
            sections.append({
                "section": sec_title,
                "text": block,
            })

        if sections:
            parsed["pages_or_sections"] = sections

        return parsed

    @staticmethod
    def _parse_csv(raw_bytes: bytes, filename: str, file_size: int) -> Dict[str, Any]:
        """Extract CSV tabular data as structured passage records."""
        for encoding in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                decoded = raw_bytes.decode(encoding)
                break
            except Exception:
                decoded = ""

        reader = csv.reader(io.StringIO(decoded))
        rows = list(reader)
        if not rows:
            return DocumentParser._parse_text(raw_bytes, filename, file_size)

        header = rows[0]
        records = []
        formatted_passages = []

        for r_idx, row in enumerate(rows[1:]):
            if not any(row):
                continue
            row_dict = {}
            for col_idx, val in enumerate(row):
                col_name = header[col_idx] if col_idx < len(header) else f"Col_{col_idx}"
                row_dict[col_name] = val.strip()

            passage_line = ", ".join([f"{k}: {v}" for k, v in row_dict.items() if v])
            records.append({
                "section": f"Record {r_idx + 1}",
                "text": passage_line,
            })
            formatted_passages.append(f"Row {r_idx + 1}: {passage_line}")

        combined_text = f"CSV Dataset: {filename}\nHeaders: {', '.join(header)}\n\n" + "\n".join(formatted_passages)

        return {
            "filename": filename,
            "extension": ".csv",
            "size_bytes": file_size,
            "text": combined_text,
            "pages_or_sections": records,
            "metadata": {"row_count": len(rows) - 1, "columns": header},
        }


# -----------------------------------------------------------------------------
# Chunking & Pipeline Ingestion
# -----------------------------------------------------------------------------
class DocumentChunker:
    """
    Splits document texts into semantic passages with automatic date detection
    and complete source traceability metadata.
    """

    @staticmethod
    def chunk_document(
        parsed_doc: Dict[str, Any],
        default_timestamp: Optional[str] = None,
        max_chunk_chars: int = 500,
        overlap_chars: int = 60,
    ) -> List[Dict[str, Any]]:
        """
        Splits parsed document sections/text into chunks retaining source metadata.
        """
        filename = parsed_doc.get("filename", "unknown_document")
        file_ext = parsed_doc.get("extension", "")
        file_size = parsed_doc.get("size_bytes", 0)
        sections = parsed_doc.get("pages_or_sections", [])

        chunks = []
        chunk_counter = 1

        if sections:
            for sec in sections:
                sec_name = sec.get("section") or f"Page {sec.get('page_number', 1)}"
                sec_text = sec.get("text", "").strip()
                if not sec_text:
                    continue

                # Split long sections into sliding windows
                if len(sec_text) <= max_chunk_chars:
                    ts = detect_dates_in_text(sec_text, fallback_date=default_timestamp)
                    chunks.append({
                        "chunk_id": f"{filename}_chunk_{chunk_counter:03d}",
                        "text": sec_text,
                        "timestamp": ts,
                        "source_file": filename,
                        "file_type": file_ext,
                        "file_size": file_size,
                        "section_or_page": str(sec_name),
                        "chunk_index": chunk_counter,
                    })
                    chunk_counter += 1
                else:
                    # Sliding window chunking
                    start = 0
                    while start < len(sec_text):
                        end = min(start + max_chunk_chars, len(sec_text))
                        # Try to break at sentence or newline boundary
                        if end < len(sec_text):
                            last_break = max(sec_text.rfind(". ", start, end), sec_text.rfind("\n", start, end))
                            if last_break > start + 100:
                                end = last_break + 1

                        sub_text = sec_text[start:end].strip()
                        if sub_text:
                            ts = detect_dates_in_text(sub_text, fallback_date=default_timestamp)
                            chunks.append({
                                "chunk_id": f"{filename}_chunk_{chunk_counter:03d}",
                                "text": sub_text,
                                "timestamp": ts,
                                "source_file": filename,
                                "file_type": file_ext,
                                "file_size": file_size,
                                "section_or_page": str(sec_name),
                                "chunk_index": chunk_counter,
                            })
                            chunk_counter += 1

                        start = end - overlap_chars if end < len(sec_text) else len(sec_text)
        else:
            # Chunk flat text
            full_text = parsed_doc.get("text", "").strip()
            if full_text:
                ts = detect_dates_in_text(full_text, fallback_date=default_timestamp)
                chunks.append({
                    "chunk_id": f"{filename}_chunk_001",
                    "text": full_text[:max_chunk_chars],
                    "timestamp": ts,
                    "source_file": filename,
                    "file_type": file_ext,
                    "file_size": file_size,
                    "section_or_page": "Full Document",
                    "chunk_index": 1,
                })

        # Update total chunks count in metadata
        total_chunks = len(chunks)
        for c in chunks:
            c["total_chunks"] = total_chunks

        return chunks
