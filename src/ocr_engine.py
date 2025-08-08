# src/ocr_engine.py

import pytesseract
import easyocr
from PIL import Image
import numpy as np
import cv2
class OCREngine:
    """A wrapper for various OCR engines."""
    
    def __init__(self, engine='tesseract'):
        if engine not in ['tesseract', 'easyocr']:
            raise ValueError("Engine must be 'tesseract' or 'easyocr'")
        self.engine = engine
        
        if self.engine == 'easyocr':
            # Initialize EasyOCR reader only once
            self.reader = easyocr.Reader(['en']) # Add other languages if needed

    def extract_text(self, image):
        """
        Extracts raw text from a given image (in OpenCV format)[cite: 2].
        """
        if self.engine == 'tesseract':
            # Tesseract works best with preprocessed (binarized) images
            # Convert OpenCV image (BGR) to RGB for pytesseract
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            try:
                text = pytesseract.image_to_string(rgb_image)
                return text
            except pytesseract.TesseractNotFoundError:
                return "Tesseract Error: Make sure Tesseract is installed and in your PATH."

        elif self.engine == 'easyocr':
            # EasyOCR often performs well on original images
            # It takes a file path or a numpy array
            result = self.reader.readtext(image)
            # Combine the text from all detected boxes
            text = ' '.join([item[1] for item in result])
            return text