import os
import glob
import time
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.model import StructuralModel

def classify_random_pdfs():
    random_dir = "dataset_extract/random_pdfs/Pdf to select initial for developer/"
    pdf_files = glob.glob(os.path.join(random_dir, "*.pdf"))
    
    if not pdf_files:
        print("No files found in random_pdfs directory.")
        return
        
    print("Loading authenticator...")
    auth = StructuralModel()
    
    print(f"\nEvaluating {len(pdf_files)} unclassified/random PDFs...\n")
    print(f"{'FILE NAME':<35} | {'STATUS':<10} | {'DETECTED BANK':<30} | {'SCORE':<5}")
    print("-" * 90)
    
    authentic_count = 0
    fake_count = 0
    start_total = time.time()
    
    for pdf in sorted(pdf_files):
        # We process each file
        file_name = os.path.basename(pdf)
        
        start_time = time.time()
        result = auth.authenticate(pdf)
        end_time = time.time()
        
        status = result['status']
        bank = str(result['detected_bank']) if result['detected_bank'] else "UNKNOWN"
        score = result['confidence_score']
        
        if status == 'AUTHENTIC':
            authentic_count += 1
        else:
            fake_count += 1
            
        print(f"{file_name:<35} | {status:<10} | {bank:<30} | {score:.3f}")
        
    end_total = time.time()
    
    print("-" * 90)
    print(f"Total Processed: {len(pdf_files)}")
    print(f"Detected as Authentic: {authentic_count}")
    print(f"Detected as Fake: {fake_count}")
    print(f"Total Time: {end_total - start_total:.2f}s")
    print(f"Average Latency: {(end_total - start_total) / len(pdf_files):.4f}s / PDF")

if __name__ == "__main__":
    classify_random_pdfs()
