import json
import io
from google import genai
from pydantic import BaseModel
from typing import List, Optional
import PIL.Image

# Define structure for individual book entries
class BookSchema(BaseModel):
    title: str
    author: Optional[str] = None
    edition: Optional[str] = None
    publisher: Optional[str] = None
    language: Optional[str] = None

# Wrapper model to guarantee a structured array output
class ShelfExtraction(BaseModel):
    books: List[BookSchema]

def extract_books_from_image(image_bytes: bytes) -> List[dict]:
    """Sends bookshelf image bytes to Gemini and extracts the structured JSON catalog."""
    # Initializes client using the GEMINI_API_KEY environment variable
    client = genai.Client()
    
    image = PIL.Image.open(io.BytesIO(image_bytes))
    
    prompt = """
    Scan this bookshelf image systematically, cubby by cubby, moving from top-left to bottom-right.
    Identify every single visible book spine. For each book, extract its title, author, edition,
    publisher, and the primary language of the title text. 
    If you cannot accurately read a specific field, leave it as null. Do not guess information.
    """
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[image, prompt],
        config={
            'response_mime_type': 'application/json',
            'response_schema': ShelfExtraction,
        },
    )
    
    try:
        # The response text is structurally guaranteed to match our Pydantic schema
        parsed_data = json.loads(response.text)
        return parsed_data.get("books", [])
    except Exception as e:
        print(f"Error parsing JSON configuration from Gemini response: {e}")
        return []