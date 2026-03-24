import os
import glob
import shutil
import time
import sys
import statistics

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.model import StructuralModel

def organize_pdfs():
    input_dir = "dataset_extract/random_pdfs/Pdf to select initial for developer/"
    output_base_dir = "classified_output"
    
    pdf_files = glob.glob(os.path.join(input_dir, "*.pdf"))
    if not pdf_files:
        print("No PDF files found to organize.")
        return

    print("Loading authenticator...")
    model = StructuralModel()
    
    # Create base output directories
    os.makedirs(os.path.join(output_base_dir, "AUTHENTIC"), exist_ok=True)
    os.makedirs(os.path.join(output_base_dir, "FAKE"), exist_ok=True)
    
    print(f"Starting classification and copying of {len(pdf_files)} files...")
    start_time = time.time()
    
    processed = 0
    fake_scores = []
    
    for pdf in pdf_files:
        file_name = os.path.basename(pdf)
        
        try:
            result = model.authenticate(pdf)
            status = result['status']
            score = result['confidence_score']
            
            # Create target directory
            if status == 'AUTHENTIC':
                bank = result['detected_bank'] or "UNKNOWN"
                target_dir = os.path.join(output_base_dir, status, bank)
            else:
                fake_scores.append(score)
                # Group fakes by score
                if score == 0.0:
                    score_folder = "Score_0.0"
                elif score < 0.25:
                    score_folder = "Score_0.01_to_0.24"
                elif score < 0.5:
                    score_folder = "Score_0.25_to_0.49"
                elif score < 0.75:
                    score_folder = "Score_0.50_to_0.74"
                else:
                    score_folder = "Score_0.75_to_0.99"
                    
                target_dir = os.path.join(output_base_dir, "FAKE", score_folder)
                
            os.makedirs(target_dir, exist_ok=True)
            
            # Target file path
            target_path = os.path.join(target_dir, file_name)
            
            # Copy file
            shutil.copy2(pdf, target_path)
            
        except Exception as e:
            print(f"Error processing {file_name}: {e}")
            
        processed += 1
        if processed % 500 == 0:
            print(f"Processed {processed}/{len(pdf_files)} files...")
            
    end_time = time.time()
    print(f"\nDone! Organized {processed} files in {end_time - start_time:.2f} seconds.")
    print(f"You can find the organized folders inside: {output_base_dir}/\n")
    
    # Calculate statistics for FAKE files
    if fake_scores:
        fake_scores.sort()
        print("=== FAKE PDFs SCORE STATISTICS ===")
        print(f"Total FAKE PDFs: {len(fake_scores)}")
        
        try:
            quantiles = statistics.quantiles(fake_scores, n=4)
            print(f"Minimum (Min)   : {min(fake_scores):.4f}")
            print(f"Quartile 1 (Q1) : {quantiles[0]:.4f}")
            print(f"Median (Q2)     : {quantiles[1]:.4f}")
            print(f"Quartile 3 (Q3) : {quantiles[2]:.4f}")
            print(f"Maximum (Max)   : {max(fake_scores):.4f}")
        except AttributeError:
            # Fallback for Python < 3.8
            n = len(fake_scores)
            print(f"Minimum (Min)   : {min(fake_scores):.4f}")
            print(f"Quartile 1 (Q1) : {fake_scores[n//4]:.4f}")
            print(f"Median (Q2)     : {fake_scores[n//2]:.4f}")
            print(f"Quartile 3 (Q3) : {fake_scores[3*n//4]:.4f}")
            print(f"Maximum (Max)   : {max(fake_scores):.4f}")
            
        # Also print the distribution of scores
        zero_scores = sum(1 for s in fake_scores if s == 0.0)
        low_scores = sum(1 for s in fake_scores if 0.0 < s <= 0.5)
        high_scores = sum(1 for s in fake_scores if s > 0.5)
        print("\n=== SCORE DISTRIBUTION ===")
        print(f"Exact 0.0 Score    : {zero_scores} files ({zero_scores/len(fake_scores)*100:.1f}%)")
        print(f"Between 0.01 - 0.50: {low_scores} files ({low_scores/len(fake_scores)*100:.1f}%)")
        print(f"Between 0.51 - 0.99: {high_scores} files ({high_scores/len(fake_scores)*100:.1f}%)")

if __name__ == "__main__":
    organize_pdfs()
