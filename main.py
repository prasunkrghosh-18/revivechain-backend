import google.generativeai as genai
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()

# Allow your Netlify frontend to talk to this
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# PASTE YOUR KEY HERE
genai.configure(api_key="AIzaSyBSsvuQzSbWW0s_yvLQe4aTkKsZavUWz7A")
model = genai.GenerativeModel('gemini-1.5-flash')

@app.post("/api/triage")
async def triage_item(file: UploadFile = File(...)):
    image_data = await file.read()
    
    # The Prompt that makes Gemini act like a Logistics Expert
    prompt = """
    Analyze this product image for a reverse logistics triage. 
    Provide:
    1. Condition (Pristine, Damaged, or Broken)
    2. Destination (Retail Restock, Repair Center, or Recycling Hub)
    3. Estimated Carbon Saved (a number in kg between 10 and 100)
    
    Return ONLY a JSON object:
    {"condition": "...", "destination": "...", "carbon_saved": 0.0}
    """
    
    # Call Gemini
    response = model.generate_content([
        prompt, 
        {"mime_type": "image/jpeg", "data": image_data}
    ])
    
    # Clean the response text (Gemini sometimes adds ```json ... ```)
    clean_json = response.text.replace('```json', '').replace('```', '').strip()
    return json.loads(clean_json)

@app.get("/api/admin/metrics")
async def get_metrics():
    return {
        "total_processed": 1248,
        "carbon_saved_total": 5240,
        "recovery_rate": 84,
        "processing_time": "1.2s"
    }
