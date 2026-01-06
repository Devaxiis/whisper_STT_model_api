from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import whisper
import os
import uuid
import shutil
from pathlib import Path
import uvicorn

app = FastAPI(
    title="Whisper STT API",
    description="Audio fayllarni matnga o'giradigan API",
    version="1.0.0"
)

# Model yuklash (ilova ishga tushganda bir marta)
print("Whisper small modeli yuklanmoqda...")
model = whisper.load_model("small")
print("Model tayyor!")

# Vaqtinchalik fayllar uchun papka
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
async def root():
    """API haqida ma'lumot"""
    return {
        "message": "Whisper STT API",
        "version": "1.0.0",
        "model": "small",
        "endpoints": {
            "POST /transcribe": "Audio faylni transkripsiya qilish",
            "POST /transcribe/with-timestamps": "Vaqt belgilari bilan transkripsiya",
            "GET /health": "API holatini tekshirish"
        }
    }

@app.get("/health")
async def health_check():
    """API ishlayotganini tekshirish"""
    return {"status": "ok", "model": "small"}

@app.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    language: str = None
):
    """
    Audio faylni transkripsiya qilish
    
    Args:
        file: Audio fayl (mp3, wav, m4a, flac)
        language: Til kodi (uz, ru, en). Agar berilmasa avtomatik aniqlaydi
    
    Returns:
        Transkripsiya natijasi
    """
    # Fayl formatini tekshirish
    allowed_extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Noto'g'ri fayl formati. Ruxsat etilgan: {', '.join(allowed_extensions)}"
        )
    
    # Noyob fayl nomi yaratish
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{file_extension}"
    
    try:
        # Faylni saqlash
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Transkripsiya parametrlari
        transcribe_options = {
            "verbose": False
        }
        if language:
            transcribe_options["language"] = language
        
        # Transkripsiya qilish
        result = model.transcribe(str(file_path), **transcribe_options)
        
        # Faylni o'chirish
        file_path.unlink()
        
        return {
            "success": True,
            "text": result["text"],
            "language": result.get("language", "unknown"),
            "filename": file.filename
        }
    
    except Exception as e:
        # Xatolik yuz bersa faylni o'chirish
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Xatolik: {str(e)}")

@app.post("/transcribe/with-timestamps")
async def transcribe_with_timestamps(
    file: UploadFile = File(...),
    language: str = None
):
    """
    Vaqt belgilari bilan transkripsiya
    
    Args:
        file: Audio fayl
        language: Til kodi (ixtiyoriy)
    
    Returns:
        Segmentlar va vaqt belgilari bilan transkripsiya
    """
    allowed_extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Noto'g'ri fayl formati. Ruxsat etilgan: {', '.join(allowed_extensions)}"
        )
    
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{file_extension}"
    
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        transcribe_options = {"verbose": False}
        if language:
            transcribe_options["language"] = language
        
        result = model.transcribe(str(file_path), **transcribe_options)
        
        file_path.unlink()
        
        # Segmentlarni formatlash
        segments = []
        for segment in result["segments"]:
            segments.append({
                "id": segment["id"],
                "start": round(segment["start"], 2),
                "end": round(segment["end"], 2),
                "text": segment["text"].strip()
            })
        
        return {
            "success": True,
            "text": result["text"],
            "language": result.get("language", "unknown"),
            "segments": segments,
            "filename": file.filename
        }
    
    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Xatolik: {str(e)}")

@app.post("/transcribe/translate")
async def transcribe_and_translate(file: UploadFile = File(...)):
    """
    Audio faylni transkripsiya qilish va ingliz tiliga tarjima qilish
    
    Args:
        file: Audio fayl
    
    Returns:
        Ingliz tilidagi transkripsiya
    """
    allowed_extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Noto'g'ri fayl formati. Ruxsat etilgan: {', '.join(allowed_extensions)}"
        )
    
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{file_extension}"
    
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        result = model.transcribe(str(file_path), task="translate", verbose=False)
        
        file_path.unlink()
        
        return {
            "success": True,
            "text": result["text"],
            "original_language": result.get("language", "unknown"),
            "translated_to": "en",
            "filename": file.filename
        }
    
    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Xatolik: {str(e)}")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🎙️  Whisper STT API ishga tushmoqda...")
    print("="*60)
    print("📍 API manzil: http://localhost:8000")
    print("📚 Dokumentatsiya: http://localhost:8000/docs")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
