# src/main.py

import os
import json
import argparse
from tqdm import tqdm
from preprocessing import run_preprocessing_pipeline
from ocr_engine import OCREngine
from information_extractor import InformationExtractor

def process_document(file_path, output_dir, ocr_engine):
    """
    Full pipeline for a single document:
    Preprocessing -> OCR -> Information Extraction 
    """
    print(f"Processing {file_path}...")
    
    # 1. Preprocessing
    processed_images = run_preprocessing_pipeline(file_path)
    
    base_filename = os.path.splitext(os.path.basename(file_path))[0]
    full_text = ""
    
    # Process each page of the document
    for i, page_data in enumerate(processed_images):
        # Choose the best image for the selected OCR engine
        image_for_ocr = page_data['processed_for_ocr'] if ocr_engine.engine == 'tesseract' else page_data['original']
        
        # 2. OCR
        text = ocr_engine.extract_text(image_for_ocr)
        full_text += text + "\n\n"
        
    # 3. Information Extraction
    extractor = InformationExtractor(full_text)
    extracted_data = extractor.extract()
    
    # 4. Output results as structured JSON 
    output_data = {
        "file_name": os.path.basename(file_path),
        "extraction_results": extracted_data,
        "raw_text": full_text
    }
    
    output_path = os.path.join(output_dir, f"{base_filename}.json")
    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=4)
        
    print(f"Successfully processed and saved results to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="OCR and Information Extraction Pipeline.")
    parser.add_argument("input_folder", type=str, help="Path to the folder containing documents to process.")
    parser.add_argument("output_folder", type=str, help="Path to the folder where JSON outputs will be saved.")
    parser.add_argument("--ocr_engine", type=str, default="tesseract", choices=["tesseract", "easyocr"], help="Choose the OCR engine to use.")
    
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    if not os.path.exists(args.output_folder):
        os.makedirs(args.output_folder)
        
    # Initialize the OCR engine
    ocr = OCREngine(engine=args.ocr_engine)
    
    # Process all files in the input folder
    doc_files = [f for f in os.listdir(args.input_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.pdf'))]
    
    if not doc_files:
        print("No documents found in the input folder.")
        return

    # Provides a CLI demo that processes a folder of documents [cite: 12]
    for filename in tqdm(doc_files, desc="Processing Documents"):
        file_path = os.path.join(args.input_folder, filename)
        try:
            process_document(file_path, args.output_folder, ocr)
        except Exception as e:
            print(f"Error processing {filename}: {e}")

if __name__ == "__main__":
    main()