# src/preprocessing.py

import cv2
import numpy as np
from PIL import Image
from pdf2image import convert_from_path
import os

def load_image(image_path):
    """
    Loads an image or PDF from a path and returns a list of OpenCV images.
    Handles PDF, PNG, JPEG formats[cite: 5].
    """
    _, file_extension = os.path.splitext(image_path)
    
    if file_extension.lower() == '.pdf':
        images = convert_from_path(image_path)
        return [cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR) for image in images]
    else:
        return [cv2.imread(image_path)]

def deskew(image):
    """Deskews an image."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.bitwise_not(gray)
    coords = np.column_stack(np.where(gray > 0))
    angle = cv2.minAreaRect(coords)[-1]
    
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
        
    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return rotated

def denoise(image):
    """Applies non-local means denoising."""
    return cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)

def binarize(image):
    """Converts an image to black and white."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

def run_preprocessing_pipeline(image_path):
    """
    Runs the full modular preprocessing pipeline[cite: 5].
    1. Loads the document
    2. Applies image enhancement steps [cite: 4]
    """
    images = load_image(image_path)
    processed_images = []
    
    for img in images:
        # We apply deskewing first, as it's most effective on the original image
        deskewed_img = deskew(img)
        # Denoising can help clean up the image before binarization
        denoised_img = denoise(deskewed_img)
        # Binarization is often a final step for OCR engines like Tesseract
        # For EasyOCR, often the original or just deskewed image is better.
        # We'll return both for flexibility.
        binarized_img = binarize(denoised_img)
        processed_images.append({
            'original': img,
            'processed_for_ocr': binarized_img 
        })
        
    return processed_images