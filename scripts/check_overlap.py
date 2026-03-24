import os
import glob
import hashlib

def get_file_hash(filepath):
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        buf = f.read()
        hasher.update(buf)
    return hasher.hexdigest()

dir_clean = "dataset_extract/Examples cleaned for developer/Examples cleaned for developer"
dir_random = "dataset_extract/random_pdfs/Pdf to select initial for developer"

clean_files = []
for root, _, files in os.walk(dir_clean):
    for f in files:
        if f.lower().endswith('.pdf'):
            clean_files.append(os.path.join(root, f))

random_files = glob.glob(os.path.join(dir_random, "*.pdf"))

print(f"Clean dataset size: {len(clean_files)}")
print(f"Random dataset size: {len(random_files)}")

# Check overlap by filename
clean_names = set(os.path.basename(f) for f in clean_files)
random_names = set(os.path.basename(f) for f in random_files)
name_overlap = clean_names.intersection(random_names)
print(f"Overlap by exact filename: {len(name_overlap)}")

# Check overlap by file hash
print("Calculating hashes...")
clean_hashes = set(get_file_hash(f) for f in clean_files)
random_hashes = set(get_file_hash(f) for f in random_files)
hash_overlap = clean_hashes.intersection(random_hashes)
print(f"Overlap by exact file content (MD5 hash): {len(hash_overlap)}")

