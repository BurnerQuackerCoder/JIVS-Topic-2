# File: backend/main.py

import os
import google.generativeai as genai
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Import the functions from our new service file
from services import scan_repository

# Load environment variables
load_dotenv()

app = FastAPI()

# Configure CORS to allow our frontend to connect
origins = ["http://localhost:4200"] # Default Angular port
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini API
try:
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    print("Gemini API configured successfully.")
except Exception as e:
    print(f"Error configuring Gemini API: {e}")

# Pydantic model for validating the incoming request
class RepoInput(BaseModel):
    path: str

@app.post("/analyze-repository")
async def analyze_repository_endpoint(repo_input: RepoInput):
    """
    Receives a folder path, scans it, and returns a high-level analysis.
    """
    folder_path = repo_input.path
    if not os.path.isdir(folder_path):
        raise HTTPException(status_code=400, detail="Invalid folder path provided.")
    
    try:
        analysis_data = scan_repository(folder_path)
        return analysis_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred during analysis: {str(e)}")