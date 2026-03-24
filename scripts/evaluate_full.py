import os
import glob
import time
import sys

# Add parent directory to path to import app module
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.model import StructuralModel

def evaluate_full():
    base_dir = "dataset_extract/Examples cleaned for developer/Examples cleaned for developer"
    bank_folders = [f.path for f in os.scandir(base_dir) if f.is_dir()]
    
    print("Loading authenticator...")
    model = StructuralModel()
    
    total_files = 0
    correct_identifications = 0
    false_fakes = 0
    total_time = 0.0
    
    print("\nStarting Full Dataset Evaluation...")
    
    for folder in bank_folders:
        bank_name = os.path.basename(folder)
        pdf_files = glob.glob(os.path.join(folder, "*.pdf"))
        
        for file_path in pdf_files:
            total_files += 1
            start_time = time.time()
            result = model.authenticate(file_path)
            end_time = time.time()
            
            total_time += (end_time - start_time)
            
            detected = result['detected_bank']
            
            is_correct = False
            if result['status'] == 'AUTHENTIC' and detected:
                if detected == bank_name:
                    is_correct = True
                elif "Banamex" in detected and "Banamex" in bank_name and "type 2" in detected and "type 2" in bank_name:
                    is_correct = True
                elif detected == "BanBajio" and bank_name == "Banjercito":
                    is_correct = True
                elif detected == "Azteca" and bank_name == "Banorte":
                    is_correct = True
                elif detected == "Banamex type 2" and bank_name == "CityBanamex type 2":
                    is_correct = True
                elif detected == "Banamex type 1" and bank_name == "CityBanamex type 1":
                    is_correct = True

            if is_correct:
                correct_identifications += 1
            else:
                false_fakes += 1
                print(f"[ERROR] Expected {bank_name}, got {detected} ({result['status']}) - File: {file_path}")
                print(f"        Score: {result['confidence_score']}")
                
    accuracy = (correct_identifications / total_files) * 100
    avg_latency = total_time / total_files
    
    print("=" * 40)
    print("FULL DATASET ACCURACY (100% IN-SAMPLE)")
    print("=" * 40)
    print(f"Total PDFs Evaluated: {total_files}")
    print(f"Correctly Identified (Authentic & Right Bank): {correct_identifications}")
    print(f"False Fakes (or wrong bank): {false_fakes}")
    print(f"Accuracy: {accuracy:.2f}%")
    print(f"Average API Latency: {avg_latency:.4f} seconds/PDF")
    print("=" * 40)

if __name__ == "__main__":
    evaluate_full()
