from fastapi import UploadFile, HTTPException
from typing import Optional
import PyPDF2
from docx import Document
import io


class DocumentProcessor:
    """
    Utility class for extracting text from various document formats.

    Supports: PDF, DOCX, TXT
    """

    @staticmethod
    async def extract_text(file: UploadFile) -> str:
        """
        Extract text from uploaded document.

        Args:
            file: Uploaded file (PDF, DOCX, or TXT)

        Returns:
            Extracted text content

        Raises:
            HTTPException: If file type is unsupported or extraction fails
        """
        file_extension = file.filename.lower().split('.')[-1] if file.filename else ''

        try:
            content = await file.read()

            if file_extension == 'pdf':
                return DocumentProcessor._extract_from_pdf(content)
            elif file_extension == 'docx':
                return DocumentProcessor._extract_from_docx(content)
            elif file_extension == 'txt':
                return DocumentProcessor._extract_from_txt(content)
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type: {file_extension}. Supported types: PDF, DOCX, TXT"
                )

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to extract text from document: {str(e)}"
            )

    @staticmethod
    def _extract_from_pdf(content: bytes) -> str:
        """Extract text from PDF file."""
        pdf_file = io.BytesIO(content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)

        text_parts = []
        for page in pdf_reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)

        extracted_text = '\n\n'.join(text_parts)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the PDF. The file might be image-based or empty."
            )

        return extracted_text.strip()

    @staticmethod
    def _extract_from_docx(content: bytes) -> str:
        """Extract text from DOCX file."""
        docx_file = io.BytesIO(content)
        doc = Document(docx_file)

        text_parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        extracted_text = '\n\n'.join(text_parts)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the DOCX file. The file might be empty."
            )

        return extracted_text.strip()

    @staticmethod
    def _extract_from_txt(content: bytes) -> str:
        """Extract text from TXT file."""
        try:
            # Try UTF-8 first
            text = content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                # Fallback to latin-1
                text = content.decode('latin-1')
            except UnicodeDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail="Unable to decode text file. Please ensure it's a valid text file."
                )

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="The text file is empty."
            )

        return text.strip()
