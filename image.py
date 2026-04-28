from google import genai
from google.genai import types

# 1. Initialize client with your API key
client = genai.Client(api_key="AIzaSyCeMqMYWDafIEOWY4YPsKEt7iQFbgNfv5M")

# 2. Load your image (WEBP)
with open('./download.jpg', 'rb') as f:
    img_bytes = f.read()

# 3. Send the image + prompt asking only for names
resp = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=[
        types.Part.from_bytes(
            data=img_bytes,
            mime_type='image/webp'
        ),
        """You are an expert mechanical inspector.
Analyze the provided image and give structured output in JSON format.

Extract the following:

part_name – The exact name of the machine part in the image.

damage_status – "damaged" or "not_damaged".

description_of_issue – Brief explanation of what you observe (cracks, wear, rust, deformation, missing elements, etc.).

should_replace – "yes" or "no" based on safety and usability.

confidence – A percentage indicating your confidence.

If the image is unclear or obstructed, state "uncertain"
"""
    ]
)

print(resp.text)