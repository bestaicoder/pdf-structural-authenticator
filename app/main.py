from fastapi import FastAPI, UploadFile, File, HTTPException
import shutil
import os
import time
from .model import StructuralModel

app = FastAPI(title="Bank PDF Authenticator API")

# Initialize model on startup
print("Loading PDF Structural Model...")
model = StructuralModel()

@app.post("/verify")
async def verify_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
    temp_path = f"/tmp/{int(time.time())}_{file.filename}"
    
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        result = model.authenticate(temp_path)
        
        # Keep only the most needed data for the API response
        return {
            "status": result["status"],
            "detected_bank": result["detected_bank"],
            "confidence_score": result["confidence_score"]
        }
        
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.get("/health")
def health_check():
    return {"status": "ok", "indexed_banks": len(model.profiles)}

# For testing directly via CLI
if __name__ == "__main__":
    import sys
    import json
    if len(sys.argv) > 1:
        res = model.authenticate(sys.argv[1])
        print(json.dumps(res, indent=2))
    else:
        print("Usage: python3 -m app.main <pdf_file>")
