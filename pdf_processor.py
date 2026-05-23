"""
PDF Processing Module
====================

Handles PDF file processing, text extraction, and content analysis.
Supports multiple PDF libraries for robust text extraction.
"""

import os
import sys
from datetime import datetime
import re
from typing import Dict, List, Optional

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

class PDFProcessor:
    """Handles PDF processing and text extraction"""
    
    def __init__(self):
        """Initialize the PDF processor"""
        self.supported_methods = []
        
        if PDFPLUMBER_AVAILABLE:
            self.supported_methods.append("pdfplumber")
        if PYMUPDF_AVAILABLE:
            self.supported_methods.append("pymupdf")
        if PYPDF2_AVAILABLE:
            self.supported_methods.append("pypdf2")
        
        print(f"[PDF Processor] Available methods: {self.supported_methods}")
        
        if not self.supported_methods:
            raise ImportError("No PDF processing libraries available! Please install pdfplumber, PyMuPDF, or PyPDF2")
    
    def process_pdf(self, file_path: str) -> Optional[Dict]:
        """
        Process a PDF file and extract all relevant content
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted content and metadata
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        print(f"[PDF Processor] Processing: {os.path.basename(file_path)}")
        
        # Try different extraction methods in order of preference
        for method in self.supported_methods:
            try:
                content = self._extract_with_method(file_path, method)
                if content and content.get('text', '').strip():
                    print(f"[PDF Processor] Successfully extracted with {method}")
                    return content
            except Exception as e:
                print(f"[PDF Processor] Method {method} failed: {e}")
                continue
        
        # If all methods fail, return basic metadata
        print(f"[PDF Processor] All extraction methods failed for {file_path}")
        return {
            'filename': os.path.basename(file_path),
            'filepath': file_path,
            'text': "",
            'pages': 0,
            'word_count': 0,
            'processed_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'extraction_method': 'failed',
            'error': 'Could not extract text from PDF'
        }
    
    def _extract_with_method(self, file_path: str, method: str) -> Dict:
        """Extract content using a specific method"""
        
        if method == "pdfplumber":
            return self._extract_with_pdfplumber(file_path)
        elif method == "pymupdf":
            return self._extract_with_pymupdf(file_path)
        elif method == "pypdf2":
            return self._extract_with_pypdf2(file_path)
        else:
            raise ValueError(f"Unknown extraction method: {method}")
    
    def _extract_with_pdfplumber(self, file_path: str) -> Dict:
        """Extract content using pdfplumber (best for tables and complex layouts)"""
        import pdfplumber
        
        text_content = []
        total_pages = 0
        tables_found = 0
        
        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            
            for page_num, page in enumerate(pdf.pages, 1):
                # Extract text
                page_text = page.extract_text()
                if page_text:
                    # Clean up the text
                    page_text = self._clean_text(page_text)
                    text_content.append(f"\n--- Page {page_num} ---\n{page_text}")
                
                # Try to extract tables
                try:
                    tables = page.extract_tables()
                    if tables:
                        tables_found += len(tables)
                        for i, table in enumerate(tables):
                            table_text = self._format_table(table, page_num, i+1)
                            text_content.append(table_text)
                except:
                    pass  # Skip tables if extraction fails
        
        full_text = "\n".join(text_content)
        
        return {
            'filename': os.path.basename(file_path),
            'filepath': file_path,
            'text': full_text,
            'pages': total_pages,
            'word_count': len(full_text.split()),
            'processed_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'extraction_method': 'pdfplumber',
            'tables_found': tables_found,
            'sections': self._identify_sections(full_text)
        }
    
    def _extract_with_pymupdf(self, file_path: str) -> Dict:
        """Extract content using PyMuPDF (fast and reliable)"""
        import fitz
        
        doc = fitz.open(file_path)
        text_content = []
        total_pages = len(doc)
        
        for page_num in range(total_pages):
            page = doc[page_num]
            page_text = page.get_text()
            
            if page_text:
                page_text = self._clean_text(page_text)
                text_content.append(f"\n--- Page {page_num + 1} ---\n{page_text}")
        
        doc.close()
        full_text = "\n".join(text_content)
        
        return {
            'filename': os.path.basename(file_path),
            'filepath': file_path,
            'text': full_text,
            'pages': total_pages,
            'word_count': len(full_text.split()),
            'processed_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'extraction_method': 'pymupdf',
            'sections': self._identify_sections(full_text)
        }
    
    def _extract_with_pypdf2(self, file_path: str) -> Dict:
        """Extract content using PyPDF2 (fallback method)"""
        import PyPDF2
        
        text_content = []
        total_pages = 0
        
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            total_pages = len(pdf_reader.pages)
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                page_text = page.extract_text()
                
                if page_text:
                    page_text = self._clean_text(page_text)
                    text_content.append(f"\n--- Page {page_num} ---\n{page_text}")
        
        full_text = "\n".join(text_content)
        
        return {
            'filename': os.path.basename(file_path),
            'filepath': file_path,
            'text': full_text,
            'pages': total_pages,
            'word_count': len(full_text.split()),
            'processed_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'extraction_method': 'pypdf2',
            'sections': self._identify_sections(full_text)
        }
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page numbers and headers/footers patterns
        text = re.sub(r'\n\d+\n', '\n', text)  # Remove standalone page numbers
        
        # Fix common PDF extraction issues
        text = text.replace('\u00a0', ' ')  # Replace non-breaking space
        text = text.replace('\u2019', "'")  # Replace smart quotes
        text = text.replace('\u2018', "'")
        text = text.replace('\u201c', '"')
        text = text.replace('\u201d', '"')
        
        return text.strip()
    
    def _format_table(self, table: List[List], page_num: int, table_num: int) -> str:
        """Format extracted table data as text"""
        if not table:
            return ""
        
        table_text = f"\n--- Table {table_num} on Page {page_num} ---\n"
        
        for row in table:
            if row and any(cell for cell in row if cell):  # Skip empty rows
                row_text = " | ".join(str(cell or "") for cell in row)
                table_text += row_text + "\n"
        
        return table_text
    
    def _identify_sections(self, text: str) -> List[Dict]:
        """Identify sections/chapters in the text"""
        sections = []
        lines = text.split('\n')
        current_section = None
        
        # Common section patterns
        section_patterns = [
            r'^(Chapter|CHAPTER)\s+\d+',
            r'^(\d+\.)\s+[A-Z]',
            r'^[A-Z][A-Z\s]{10,}$',  # ALL CAPS headings
            r'^\d+\.\d+\s+[A-Z]',    # Numbered subsections
        ]
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Check if this line looks like a section header
            is_section = False
            for pattern in section_patterns:
                if re.match(pattern, line):
                    is_section = True
                    break
            
            if is_section:
                # Save previous section
                if current_section:
                    sections.append(current_section)
                
                # Start new section
                current_section = {
                    'title': line,
                    'start_line': i,
                    'content': []
                }
            elif current_section:
                current_section['content'].append(line)
        
        # Save last section
        if current_section:
            sections.append(current_section)
        
        return sections
    
    def get_document_summary(self, doc_data: Dict) -> str:
        """Generate a quick summary of the document"""
        if not doc_data or not doc_data.get('text'):
            return "No content available"
        
        text = doc_data['text']
        words = text.split()
        
        # Get first few sentences for summary
        sentences = text.split('.')[:5]  # First 5 sentences
        summary = '. '.join(sentences) + '.'
        
        if len(summary) > 500:
            summary = summary[:500] + "..."
        
        return summary
    
    def search_in_document(self, doc_data: Dict, query: str) -> List[Dict]:
        """Search for text within a document"""
        if not doc_data or not doc_data.get('text'):
            return []
        
        text = doc_data['text']
        query = query.lower()
        results = []
        
        # Split into lines for context
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            if query in line.lower():
                # Get context (line before and after)
                context_start = max(0, i-1)
                context_end = min(len(lines), i+2)
                context = ' '.join(lines[context_start:context_end])
                
                results.append({
                    'line_number': i+1,
                    'context': context,
                    'match': line.strip()
                })
        
        return results[:10]  # Return top 10 matches

def test_pdf_processor():
    """Test the PDF processor with sample files"""
    processor = PDFProcessor()
    
    print("PDF Processor Test")
    print("=================")
    print(f"Available extraction methods: {processor.supported_methods}")
    
    # This would be used to test with actual PDF files
    # result = processor.process_pdf("sample.pdf")
    # print(f"Processed: {result}")

if __name__ == "__main__":
    test_pdf_processor()
