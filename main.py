from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sqlite3
import os

from app.database import init_db, insert_books_batch
from app.drive_service import download_images_from_folder
from app.gemini_service import extract_books_from_image

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Enforces database initialization instantly upon application boot
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def batch_processing_pipeline(folder_id: str):
    """Processes entire Google Drive folders in the background."""
    print(f"Beginning asynchronous batch processing folder pipeline: {folder_id}")
    try:
        for name, img_bytes in download_images_from_folder(folder_id):
            print(f"Streaming file content into vision parsing pipeline: {name}")
            extracted_books = extract_books_from_image(img_bytes)
            if extracted_books:
                insert_books_batch(extracted_books)
                print(f"Successfully processed and recorded {len(extracted_books)} books from {name}")
        print("Batch storage pipeline sync complete.")
    except Exception as e:
        print(f"Pipeline error occurred during batch sync loop execution: {e}")

@app.get("/")
def serve_dashboard():
    """Serves the front-end user control platform layout file."""
    frontend_path = os.path.join("frontend", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    raise HTTPException(status_code=404, detail="Frontend layout index file missing.")

@app.get("/api/books")
def fetch_catalog_collection():
    """Retrieves all indexed catalog books saved into SQLite database storage."""
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books ORDER BY title ASC")
    records = cursor.fetchall()
    conn.close()
    return [dict(row) for row in records]

@app.post("/api/sync")
def trigger_drive_sync(folder_id: str, background_tasks: BackgroundTasks):
    """Triggers background extraction matching the target Google Drive directory identifier."""
    if not folder_id.strip():
        raise HTTPException(status_code=400, detail="Target processing folder ID value cannot be empty.")
    background_tasks.add_task(batch_processing_pipeline, folder_id)
    return {"status": "Sync execution engine launched into system background process successfully."}