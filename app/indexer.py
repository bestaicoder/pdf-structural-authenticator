import os
import json
import glob
from features import extract_pdf_features

def build_profiles(base_dir: str, output_file: str):
    profiles = {}
    
    bank_folders = [f.path for f in os.scandir(base_dir) if f.is_dir()]
    
    for folder in bank_folders:
        bank_name = os.path.basename(folder)
        pdf_files = glob.glob(os.path.join(folder, "*.pdf"))
        
        if not pdf_files:
            continue
            
        print(f"Indexing {bank_name} ({len(pdf_files)} files)...")
        
        bank_profile = {}
        
        for pdf in pdf_files:
            features = extract_pdf_features(pdf)
            for k, v in features.items():
                if k not in bank_profile:
                    bank_profile[k] = set()
                if isinstance(v, list):
                    bank_profile[k].add(tuple(v))
                else:
                    bank_profile[k].add(v)
        
        for k in bank_profile:
            bank_profile[k] = list(bank_profile[k])
            
        profiles[bank_name] = bank_profile
        
    with open(output_file, 'w') as f:
        json.dump(profiles, f, indent=2)
    
    print(f"\nProfiles built and saved to {output_file}.")

if __name__ == "__main__":
    # Base directory relative to the script execution (assuming root folder)
    base_dir = "../dataset_extract/Examples cleaned for developer/Examples cleaned for developer"
    if not os.path.exists(base_dir):
        base_dir = "dataset_extract/Examples cleaned for developer/Examples cleaned for developer"
        
    output_file = os.path.join(os.path.dirname(__file__), "bank_profiles.json")
    build_profiles(base_dir, output_file)
