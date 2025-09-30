from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field
from typing import List, Optional
import os
import uuid
import shutil
from datetime import datetime, timezone
from pathlib import Path
import base64

app = FastAPI()

# CORS setup
CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*')
if CORS_ORIGINS == '*':
    allow_origins = ['*']
else:
    allow_origins = CORS_ORIGINS.split(',')

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'test_database')

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

# Create uploads directory
uploads_dir = Path("/app/backend/uploads")
uploads_dir.mkdir(exist_ok=True)

# Pydantic models
class Photo(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    original_name: str
    uploader_name: str
    description: str
    upload_date: str
    file_path: str
    file_size: int

class PhotoResponse(BaseModel):
    id: str
    filename: str
    original_name: str
    uploader_name: str
    description: str
    upload_date: str
    download_url: str
    file_size: int

@app.get("/")
async def root():
    return {"message": "FNSI Congreso 56 - Photo Sharing API"}

@app.post("/api/photos/upload", response_model=PhotoResponse)
async def upload_photo(
    file: UploadFile = File(...),
    uploader_name: str = Form(...),
    description: str = Form(...)
):
    # Validate file type
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Solo se permiten archivos de imagen")
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{str(uuid.uuid4())}{file_extension}"
    file_path = uploads_dir / unique_filename
    
    try:
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Create photo document
        photo_data = {
            "id": str(uuid.uuid4()),
            "filename": unique_filename,
            "original_name": file.filename,
            "uploader_name": uploader_name,
            "description": description,
            "upload_date": datetime.now(timezone.utc).isoformat(),
            "file_path": str(file_path),
            "file_size": file_size
        }
        
        # Save to database
        await db.photos.insert_one(photo_data)
        
        # Return response
        return PhotoResponse(
            id=photo_data["id"],
            filename=photo_data["filename"],
            original_name=photo_data["original_name"],
            uploader_name=photo_data["uploader_name"],
            description=photo_data["description"],
            upload_date=photo_data["upload_date"],
            download_url=f"/api/photos/download/{photo_data['filename']}",
            file_size=photo_data["file_size"]
        )
        
    except Exception as e:
        # Clean up file if database save fails
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error al subir la foto: {str(e)}")

@app.get("/api/photos", response_model=List[PhotoResponse])
async def get_photos():
    photos = await db.photos.find().sort("upload_date", -1).to_list(length=None)
    
    photo_responses = []
    for photo in photos:
        photo_responses.append(PhotoResponse(
            id=photo["id"],
            filename=photo["filename"],
            original_name=photo["original_name"],
            uploader_name=photo["uploader_name"],
            description=photo["description"],
            upload_date=photo["upload_date"],
            download_url=f"/api/photos/download/{photo['filename']}",
            file_size=photo["file_size"]
        ))
    
    return photo_responses

@app.get("/api/photos/download/{filename}")
async def download_photo(filename: str):
    # Find photo in database
    photo = await db.photos.find_one({"filename": filename})
    if not photo:
        raise HTTPException(status_code=404, detail="Foto no encontrada")
    
    file_path = Path(photo["file_path"])
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Archivo no encontrado en el servidor")
    
    return FileResponse(
        path=file_path,
        filename=photo["original_name"],
        media_type='application/octet-stream'
    )

@app.get("/api/photos/view/{filename}")
async def view_photo(filename: str):
    # Find photo in database
    photo = await db.photos.find_one({"filename": filename})
    if not photo:
        raise HTTPException(status_code=404, detail="Foto no encontrada")
    
    file_path = Path(photo["file_path"])
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Archivo no encontrado en el servidor")
    
    # Determine media type based on file extension
    extension = file_path.suffix.lower()
    media_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.gif': 'image/gif',
        '.webp': 'image/webp'
    }
    media_type = media_types.get(extension, 'image/jpeg')
    
    return FileResponse(path=file_path, media_type=media_type)

@app.delete("/api/photos/{photo_id}")
async def delete_photo(photo_id: str):
    # Find and delete photo
    photo = await db.photos.find_one({"id": photo_id})
    if not photo:
        raise HTTPException(status_code=404, detail="Foto no encontrada")
    
    # Delete file
    file_path = Path(photo["file_path"])
    if file_path.exists():
        file_path.unlink()
    
    # Delete from database
    await db.photos.delete_one({"id": photo_id})
    
    return {"message": "Foto eliminada exitosamente"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)