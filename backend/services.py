# File: backend/services.py

import os
import google.generativeai as genai
import json

# A list of file extensions we want to analyze
SUPPORTED_EXTENSIONS = ['.js', '.ts', '.html', '.css', '.json']

def analyze_file_content_with_gemini(file_path: str, file_content: str) -> dict:
    """Sends file content to Gemini for analysis and returns a structured result."""
    
    prompt = f"""
    As a senior software engineer, analyze the following file.
    File Path: `{file_path}`
    Provide a concise, one-sentence summary of the file's primary purpose.
    Also, identify the main technology or library used (e.g., AngularJS, CSS, JSON).
    Return your response ONLY as a valid JSON object with two keys: "summary" and "technology".
    Do not include any other text or markdown formatting.
    File Content:
    ```
    {file_content}
    ```
    """
    
    try:
        # Use the model name that works with your key (e.g., 'gemini-1.5-pro' or 'gemini-pro')
        model = genai.GenerativeModel('gemini-2.5-pro') 
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned_response)
        
    except Exception as e:
        print(f"Error analyzing file {file_path}: {e}")
        return {"summary": "Error during analysis", "technology": "Unknown"}


# --- NEW FUNCTION START ---

def create_project_summary(analysis_data: list) -> dict:
    """Takes a list of file analyses and generates a high-level project summary."""

    # Convert the list of file analyses into a simple string format for the prompt
    formatted_analysis = "\n".join([f"- File: {d['file']}, Technology: {d['technology']}, Summary: {d['summary']}" for d in analysis_data])

    prompt = f"""
    As a lead software architect, you have been provided with an analysis of several files from a legacy web application.
    Based on this information, create a high-level project summary.

    Your summary must be a valid JSON object with the following keys:
    - "project_name": A suitable name for the project (e.g., "Product Inventory Manager").
    - "architecture": A brief description of the overall architecture (e.g., "Single-Page Application using AngularJS and a Controller-based pattern").
    - "core_features": A simple list of the main user-facing features (e.g., ["View product list", "Add/Edit products", "Delete products"]).
    - "data_flow": A one-sentence summary of how data is managed (e.g., "Data is fetched from a static JSON file and managed entirely on the client-side.").

    Here is the file analysis data:
    {formatted_analysis}
    """

    try:
        model = genai.GenerativeModel('gemini-2.5-pro')
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned_response)
    
    except Exception as e:
        print(f"Error creating project summary: {e}")
        return {"error": "Failed to generate project summary."}

# --- NEW FUNCTION END ---


# --- UPDATED FUNCTION ---
def scan_repository(folder_path: str) -> dict:
    """Scans a repository, analyzes key files, and returns a project overview."""
    
    analysis_results = []

    for root, _, files in os.walk(folder_path):
        for file in files:
            if any(file.endswith(ext) for ext in SUPPORTED_EXTENSIONS):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if len(content) < 50000:
                            file_analysis = analyze_file_content_with_gemini(file_path, content)
                            analysis_results.append({
                                "file": file_path.replace(folder_path, ''),
                                **file_analysis
                            })
                except Exception as e:
                    print(f"Could not read or analyze file {file_path}: {e}")
    
    # After analyzing all files, create the high-level summary
    project_summary = create_project_summary(analysis_results)

    # Combine everything into a final result
    final_result = {
        "project_summary": project_summary,
        "analyzed_files": analysis_results
    }
    
    return final_result