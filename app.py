import os
from flask import Flask, request, jsonify
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Get configuration from environment
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
PORT = int(os.getenv('PORT', 5000))

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY environment variable is required")

# Initialize Gemini client
client = genai.Client(api_key=GOOGLE_API_KEY)

INSPECTION_PROMPT = """You are an expert mechanical inspector.
Analyze the provided image and give structured output in JSON format.

Extract the following:

part_name – The exact name of the machine part in the image.

damage_status – "damaged" or "not_damaged".

description_of_issue – Brief explanation of what you observe (cracks, wear, rust, deformation, missing elements, etc.).

should_replace – "yes" or "no" based on safety and usability.

confidence – A percentage indicating your confidence.

If the image is unclear or obstructed, state "uncertain"
"""

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

@app.route('/inspect', methods=['POST'])
def inspect_part():
    """
    Inspect a machine part from an uploaded image
    
    Expected: multipart/form-data with 'image' file
    Returns: JSON with inspection results
    """
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({"error": "No image file provided"}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({"error": "Empty filename"}), 400
        
        # Read image bytes
        img_bytes = image_file.read()
        
        # Determine MIME type
        mime_type = image_file.content_type or 'image/jpeg'
        
        # Send to Gemini API
        resp = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                types.Part.from_bytes(
                    data=img_bytes,
                    mime_type=mime_type
                ),
                INSPECTION_PROMPT
            ]
        )
        
        # Return the response
        return jsonify({
            "success": True,
            "result": resp.text
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API information"""
    return jsonify({
        "service": "Machine Part Inspector API",
        "version": "1.0",
        "endpoints": {
            "/health": "GET - Health check",
            "/inspect": "POST - Inspect machine part (multipart/form-data with 'image' file)",
            "/": "GET - API information"
        }
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT, debug=False)