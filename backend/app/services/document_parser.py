import os
import PyPDF2
from docx import Document as DocxDocument
import magic
from typing import Dict

class DocumentParser:
    SUPPORTED_TYPES = {
        'application/pdf': 'pdf',
        'text/plain': 'txt',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
    }
    
    def __init__(self):
        self.mime = magic.Magic(mime=True)
    
    def detect_type(self, file_path: str) -> str:
        mime_type = self.mime.from_file(file_path)
        return self.SUPPORTED_TYPES.get(mime_type, 'unknown')
    
    def parse_pdf(self, file_path: str) -> str:
        text = ""
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- Sayfa {page_num + 1} ---\n"
                    text += page_text
        return text
    
    def parse_docx(self, file_path: str) -> str:
        doc = DocxDocument(file_path)
        text = []
        for para in doc.paragraphs:
            if para.text.strip():
                text.append(para.text)
        return "\n".join(text)
    
    def parse_txt(self, file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def parse(self, file_path: str) -> Dict:
        doc_type = self.detect_type(file_path)
        
        if doc_type == 'pdf':
            content = self.parse_pdf(file_path)
        elif doc_type == 'docx':
            content = self.parse_docx(file_path)
        elif doc_type == 'txt':
            content = self.parse_txt(file_path)
        else:
            raise ValueError(f"Desteklenmeyen dosya formati: {doc_type}")
        
        return {
            'content': content,
            'type': doc_type,
            'char_count': len(content),
            'word_count': len(content.split()),
            'page_count': content.count('--- Sayfa') if doc_type == 'pdf' else 1
        }