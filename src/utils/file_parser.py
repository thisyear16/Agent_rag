"""多格式文件解析器，支持 PDF/DOCX/Excel/Markdown"""

import fitz  # PyMuPDF
from docx import Document
from openpyxl import load_workbook
from pathlib import Path
from typing import List, Tuple, Optional
import re
import logging

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".md"}


class FileParser:
    """文件解析器，提取纯文本并分块"""

    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """使用 PyMuPDF 从 PDF 提取文本"""
        try:
            doc = fitz.open(file_path)
            text_parts = []
            for page in doc:
                page_text = page.get_text("text").strip()
                if page_text:
                    text_parts.append(page_text)
            doc.close()

            if not text_parts:
                return "该 PDF 无可提取文本"
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"Error parsing PDF {file_path}: {e}")
            raise

    @staticmethod
    def parse_docx(file_path: str) -> str:
        """使用 python-docx 从 DOCX 提取段落文本"""
        try:
            doc = Document(file_path)
            paragraphs = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
            return "\n".join(paragraphs)
        except Exception as e:
            logger.error(f"Error parsing DOCX {file_path}: {e}")
            raise

    @staticmethod
    def parse_excel(file_path: str) -> str:
        """使用 openpyxl 从 Excel 提取表格内容"""
        try:
            wb = load_workbook(file_path, read_only=True, data_only=True)
            sheet_texts = []
            for sheet in wb.worksheets:
                rows = []
                for row in sheet.iter_rows(values_only=True):
                    cells = [str(cell) if cell is not None else "" for cell in row]
                    line = "\t".join(cells).strip()
                    if line:
                        rows.append(line)
                if rows:
                    sheet_texts.append("\n".join(rows))
            wb.close()
            return "\n\n".join(sheet_texts)
        except Exception as e:
            logger.error(f"Error parsing Excel {file_path}: {e}")
            raise

    @staticmethod
    def parse_markdown(file_path: str) -> str:
        """从 Markdown 文件提取纯文本，去除语法标记"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()

            # 去除代码块
            text = re.sub(r"```[\s\S]*?```", lambda m: m.group(0).split("\n", 1)[-1].rsplit("\n", 1)[0] if "\n" in m.group(0) else "", text)
            # 去除行内代码
            text = re.sub(r"`([^`]+)`", r"\1", text)
            # 去除标题标记
            text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
            # 去除加粗
            text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
            # 去除斜体
            text = re.sub(r"\*(.+?)\*", r"\1", text)
            # 去除链接，保留文本
            text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
            # 去除图片
            text = re.sub(r"!\[([^\]]*)\]\([^\)]+\)", r"\1", text)
            # 去除水平线
            text = re.sub(r"^---+$", "", text, flags=re.MULTILINE)
            # 去除列表标记
            text = re.sub(r"^[\s]*[-*+]\s+", "", text, flags=re.MULTILINE)
            text = re.sub(r"^[\s]*\d+\.\s+", "", text, flags=re.MULTILINE)

            # 去除多余空行
            text = re.sub(r"\n{3,}", "\n\n", text)
            return text.strip()
        except Exception as e:
            logger.error(f"Error parsing Markdown {file_path}: {e}")
            raise

    @staticmethod
    def parse(file_path: str) -> Tuple[str, str]:
        """根据文件扩展名调用对应解析器，返回 (文本, 格式名)"""
        ext = Path(file_path).suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"不支持的文件格式: {ext}，仅支持 {', '.join(SUPPORTED_EXTENSIONS)}")

        parsers = {
            ".pdf": FileParser.parse_pdf,
            ".docx": FileParser.parse_docx,
            ".xlsx": FileParser.parse_excel,
            ".md": FileParser.parse_markdown,
        }
        text = parsers[ext](file_path)
        format_name = ext.lstrip(".")
        return text, format_name

    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = 500,
        overlap: int = 100
    ) -> List[str]:
        """按字符数分块，块间重叠切割"""
        if not text or not text.strip():
            return []

        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            if end >= len(text):
                break
            start += chunk_size - overlap

        return chunks
