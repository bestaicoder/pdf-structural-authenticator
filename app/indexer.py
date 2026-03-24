import os
import json
import glob
import sys
from features import extract_pdf_features

def add_bank_from_folder(bank_folder: str, profiles_file: str):
    """Indexes a single bank folder and updates the existing profiles."""
    if not os.path.exists(bank_folder):
        print(f"Error: Folder '{bank_folder}' does not exist.")
        return

    bank_name = os.path.basename(os.path.normpath(bank_folder))
    pdf_files = glob.glob(os.path.join(bank_folder, "*.pdf"))
    
    if not pdf_files:
        print(f"Error: No PDF files found in '{bank_folder}'.")
        return

    print(f"Indexing new bank: {bank_name} ({len(pdf_files)} files)...")
    
    # Load existing profiles
    if os.path.exists(profiles_file):
        with open(profiles_file, 'r') as f:
            profiles = json.load(f)
    else:
        profiles = {}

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
    
    # Convert sets back to lists for JSON serialization
    for k in bank_profile:
        bank_profile[k] = list(bank_profile[k])
        
    profiles[bank_name] = bank_profile
    
    with open(profiles_file, 'w') as f:
        json.dump(profiles, f, indent=2)
        
    print(f"✅ Successfully added '{bank_name}' to profiles matrix.")

def build_profiles(base_dir: str, output_file: str):
    """Rebuilds the entire profile matrix from a base directory of bank folders."""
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
    print(f"\nProfiles completely rebuilt and saved to {output_file}.")

if __name__ == "__main__":
    output_file = os.path.join(os.path.dirname(__file__), "bank_profiles.json")
    
    # CLI usage: python3 app/indexer.py --add "path/to/NewBankFolder"
    if len(sys.argv) == 3 and sys.argv[1] == "--add":
        target_folder = sys.argv[2]
        add_bank_from_folder(target_folder, output_file)
    else:
        # Default behavior: rebuild all
        base_dir = "dataset_extract/Examples cleaned for developer/Examples cleaned for developer"
        build_profiles(base_dir, output_file)

