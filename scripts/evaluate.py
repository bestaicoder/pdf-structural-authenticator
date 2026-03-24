import json
import time
from api import PDFAuthenticator

def evaluate():
    print("Loading authenticator...")
    auth = PDFAuthenticator()
    
    with open('holdout_test_set.json', 'r') as f:
        test_set = json.load(f)
        
    total_files = 0
    correct_identifications = 0
    false_fakes = 0
    total_time = 0.0
    
    print("\nStarting Holdout Evaluation...")
    
    for bank_name, files in test_set.items():
        for file_path in files:
            total_files += 1
            start_time = time.time()
            result = auth.authenticate(file_path)
            end_time = time.time()
            
            total_time += (end_time - start_time)
            
            if result['status'] == 'AUTHENTIC' and result['detected_bank'] == bank_name:
                correct_identifications += 1
            else:
                false_fakes += 1
                print(f"[MISMATCH] {file_path}")
                print(f"  Expected: {bank_name}")
                print(f"  Got: {result['detected_bank']} ({result['status']}), Score: {result['confidence_score']}")
                
    accuracy = (correct_identifications / total_files) * 100
    avg_latency = total_time / total_files
    
    print("=" * 40)
    print("HOLDOUT SET EVALUATION RESULTS")
    print("=" * 40)
    print(f"Total PDFs Evaluated: {total_files}")
    print(f"Correctly Identified (Authentic & Right Bank): {correct_identifications}")
    print(f"False Fakes (or wrong bank): {false_fakes}")
    print(f"Accuracy: {accuracy:.2f}%")
    print(f"Average API Latency: {avg_latency:.4f} seconds/PDF")
    print("=" * 40)

if __name__ == "__main__":
    evaluate()
