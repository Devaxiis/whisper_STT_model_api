from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import whisper
import os
import uuid
import shutil
from pathlib import Path
import uvicorn
from uzbek_corrector import UzbekTextCorrector

app = FastAPI(
    title="Whisper STT API",
    description="Audio fayllarni matnga o'giradigan API",
    version="1.0.0"
)

# CORS - Mobil ilovadan ishlashi uchun MUHIM!
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Barcha domenlardan ruxsat
    allow_credentials=True,
    allow_methods=["*"],  # Barcha metodlar (GET, POST, etc)
    allow_headers=["*"],  # Barcha headerlar
)

# MUHIM: Model o'lchamini o'zgartiring
# Options: tiny, base, small, medium, large
# Qancha katta bo'lsa, shuncha aniq ishlaydi
# O'ZBEK TILI UCHUN: large tavsiya etiladi
MODEL_SIZE = "large"  # O'zbek tili uchun large eng yaxshi

# Model yuklash (ilova ishga tushganda bir marta)
print(f"Whisper {MODEL_SIZE} modeli yuklanmoqda...")
model = whisper.load_model(MODEL_SIZE)
print("Model tayyor!")

# O'zbek tili uchun corrector
text_corrector = UzbekTextCorrector()

# Vaqtinchalik fayllar uchun papka
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
async def root():
    """API haqida ma'lumot"""
    return {
        "message": "Whisper STT API",
        "version": "1.0.0",
        "model": MODEL_SIZE,
        "endpoints": {
            "POST /transcribe": "Audio faylni transkripsiya qilish",
            "POST /transcribe/with-timestamps": "Vaqt belgilari bilan transkripsiya",
            "GET /health": "API holatini tekshirish"
        }
    }

@app.get("/health")
async def health_check():
    """API ishlayotganini tekshirish"""
    return {"status": "ok", "model": MODEL_SIZE}

@app.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    language: str = None,
    initial_prompt: str = None
):
    """
    Audio faylni transkripsiya qilish
    
    Args:
        file: Audio fayl (mp3, wav, m4a, flac)
        language: Til kodi (uz, ru, en). Agar berilmasa avtomatik aniqlaydi
        initial_prompt: Boshlang'ich matn (model sifatini oshiradi)
    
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
        
        # YAXSHILANGAN transkripsiya parametrlari
        transcribe_options = {
            "verbose": False,
            "temperature": 0.0,  # 0.0 = eng aniq, 1.0 = ko'proq kreativ
            "compression_ratio_threshold": 2.4,
            "logprob_threshold": -1.0,
            "no_speech_threshold": 0.5,  # 0.6 dan 0.5 ga pasaytirildi
            "condition_on_previous_text": True,
            "fp16": False  # CPU uchun
        }
        
        # Tilni belgilash (MUHIM - aniqlikni oshiradi)
        # Agar til berilmasa, uzbek tilini default qilamiz
        if language:
            transcribe_options["language"] = language
        else:
            # Default til - o'zbek
            transcribe_options["language"] = "uz"
            print("⚠️ Til belgilanmagan, default: uzbek")
        
        # Initial prompt (Model sifatini oshiradi)
        if initial_prompt:
            transcribe_options["initial_prompt"] = initial_prompt
        elif language == "uz" or not language:
            # O'zbek tili uchun maxsus prompt
            transcribe_options["initial_prompt"] = (
                "Salom. Assalomu alaykum. "
                "Men o'zbek tilida gaplashyapman. "
                "Matn to'g'ri yoziladi."
            )
        elif language == "ru":
            transcribe_options["initial_prompt"] = (
                "Здравствуйте. Привет. "
                "Я говорю на русском языке. "
                "Текст написан правильно."
            )
        
        # Transkripsiya qilish
        print(f"🎙️ Transkripsiya boshlanmoqda: {file.filename}")
        print(f"📝 Til: {transcribe_options.get('language', 'auto')}")
        
        result = model.transcribe(str(file_path), **transcribe_options)
        
        # Natijani tekshirish
        detected_lang = result.get("language", "unknown")
        text = result["text"].strip()
        
        print(f"✅ Transkripsiya tugadi")
        print(f"🌍 Aniqlangan til: {detected_lang}")
        print(f"📄 Matn uzunligi: {len(text)} belgi")
        
        # Agar matn bo'sh yoki noto'g'ri bo'lsa
        if not text or len(text) < 3:
            print("⚠️ OGOHLANTIRISH: Matn topilmadi yoki juda qisqa!")
            text = "[Audio bo'sh yoki shovqinli]"
        
        # Agar til noto'g'ri aniqlansa
        if detected_lang not in ['uz', 'ru', 'en', 'tr'] and language:
            print(f"⚠️ OGOHLANTIRISH: Til noto'g'ri aniqlangan: {detected_lang}, Kutilgan: {language}")
        
        # Faylni o'chirish
        file_path.unlink()
        
        return {
            "success": True,
            "text": text,
            "language": detected_lang,
            "filename": file.filename,
            "model": MODEL_SIZE,
            "warning": "Audio sifati past" if len(text) < 10 else None
        }
    
    except Exception as e:
        # Xatolik yuz bersa faylni o'chirish
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Xatolik: {str(e)}")

@app.post("/transcribe/with-timestamps")
async def transcribe_with_timestamps(
    file: UploadFile = File(...),
    language: str = None,
    initial_prompt: str = None
):
    """
    Vaqt belgilari bilan transkripsiya
    
    Args:
        file: Audio fayl
        language: Til kodi (ixtiyoriy)
        initial_prompt: Boshlang'ich matn (model sifatini oshiradi)
    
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
        
        transcribe_options = {
            "verbose": False,
            "temperature": 0.0,
            "compression_ratio_threshold": 2.4,
            "logprob_threshold": -1.0,
            "no_speech_threshold": 0.6,
            "condition_on_previous_text": True,
            "fp16": False
        }
        
        if language:
            transcribe_options["language"] = language
        
        if initial_prompt:
            transcribe_options["initial_prompt"] = initial_prompt
        elif language == "uz":
            transcribe_options["initial_prompt"] = (
                "Ushbu audio o'zbek tilida. "
                "Matn to'g'ri imlo va tinish belgilari bilan yoziladi."
            )
        elif language == "ru":
            transcribe_options["initial_prompt"] = (
                "Это аудио на русском языке. "
                "Текст написан с правильной орфографией и пунктуацией."
            )
        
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
            "text": result["text"].strip(),
            "language": result.get("language", "unknown"),
            "segments": segments,
            "filename": file.filename,
            "model": MODEL_SIZE
        }
    
    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Xatolik: {str(e)}")

@app.post("/transcribe/precise")
async def transcribe_precise(
    file: UploadFile = File(...),
    language: str = "uz"
):
    """
    ANIQ TRANSKRIPSIYA - Til majburiy belgilanadi
    
    Bu endpoint tilni majburiy qabul qiladi va maksimal aniqlikni ta'minlaydi.
    Mobil ilovalar uchun tavsiya etiladi.
    
    Args:
        file: Audio fayl (mp3, wav, m4a, flac)
        language: Til kodi (uz, ru, en) - MAJBURIY
    
    Returns:
        Eng aniq transkripsiya natijasi
    """
    allowed_extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Noto'g'ri fayl formati. Ruxsat etilgan: {', '.join(allowed_extensions)}"
        )
    
    # Til tekshirish - Faqat 3 ta asosiy til
    supported_languages = ['uz', 'ru', 'en']
    if language not in supported_languages:
        raise HTTPException(
            status_code=400,
            detail=f"Til qo'llab-quvvatlanmaydi. Qo'llab-quvvatlanadigan tillar: O'zbek (uz), Русский (ru), English (en)"
        )
    
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{file_extension}"
    
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # MAKSIMAL ANIQLIK UCHUN PARAMETRLAR
        transcribe_options = {
            "language": language,  # TIL MAJBURIY
            "verbose": False,
            "temperature": 0.0,  # Eng past - eng aniq
            "compression_ratio_threshold": 2.4,
            "logprob_threshold": -1.0,
            "no_speech_threshold": 0.4,  # Pastroq - ko'proq sezadi
            "condition_on_previous_text": True,
            "fp16": False,
            "word_timestamps": False,
        }
        
        # Tilga mos prompt - Faqat 3 ta til (O'zbek uchun kengaytirilgan)
        language_prompts = {
            "uz": (
                "Assalomu alaykum. Salom. Xayr. Rahmat. Iltimos. Kechirasiz. "
                "Yaxshi. Yomon. Katta. Kichik. Bugun. Ertaga. Kecha. "
                "Bir. Ikki. Uch. To'rt. Besh. "
                "Men. Sen. U. Biz. Siz. Ular. "
                "Boraman. Kelaman. Qilaman. Ko'raman. Eshitaman. "
                "Menda. Senda. Unda. Bizda. Sizda. Ularda. "
                "Bu audio o'zbek tilida. Matn to'g'ri va aniq yoziladi. "
                "O'zbekiston. Toshkent. Samarqand."
            ),
            "ru": "Привет. Здравствуйте. Спасибо. До свидания. Хорошо. Я говорю на русском языке. Текст правильный.",
            "en": "Hello. Hi. Thank you. Goodbye. Good. I speak English. The text is correct and accurate.",
        }
        
        if language in language_prompts:
            transcribe_options["initial_prompt"] = language_prompts[language]
        
        print(f"🎯 ANIQ TRANSKRIPSIYA: {file.filename}")
        print(f"📝 Til (majburiy): {language}")
        
        result = model.transcribe(str(file_path), **transcribe_options)
        
        text = result["text"].strip()
        detected_lang = result.get("language", language)
        
        print(f"✅ Tugadi - {len(text)} belgi")
        print(f"🌍 Aniqlangan til: {detected_lang}")
        print(f"📝 Asl matn: {text[:100]}...")
        
        # O'ZBEK TILI UCHUN POST-PROCESSING
        if language == "uz":
            # 1. Bengal yoki noto'g'ri harflarni tozalash
            text = text_corrector.clean_bengali_chars(text)
            print(f"🧹 Tozalangan: {text[:100]}...")
            
            # 2. Keng tarqalgan xatolarni tuzatish
            text = text_corrector.correct(text)
            print(f"✏️ Tuzatilgan: {text[:100]}...")
        
        # Ogohlantirishlar
        warnings = []
        if len(text) < 3:
            warnings.append("Audio juda qisqa yoki bo'sh")
        if detected_lang != language:
            warnings.append(f"Til mos kelmadi: kutilgan {language}, topildi {detected_lang}")
        
        file_path.unlink()
        
        return {
            "success": True,
            "text": text,
            "language": language,  # Berilgan til
            "detected_language": detected_lang,  # Aniqlangan til
            "filename": file.filename,
            "model": MODEL_SIZE,
            "mode": "precise",
            "post_processed": language == "uz",  # O'zbek uchun tuzatish qilindimi
            "warnings": warnings if warnings else None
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
        
        result = model.transcribe(
            str(file_path),
            task="translate",
            verbose=False,
            temperature=0.0,
            fp16=False
        )
        
        file_path.unlink()
        
        return {
            "success": True,
            "text": result["text"].strip(),
            "original_language": result.get("language", "unknown"),
            "translated_to": "en",
            "filename": file.filename,
            "model": MODEL_SIZE
        }
    
    except Exception as e:
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Xatolik: {str(e)}")

if __name__ == "__main__":
    print("\n" + "="*60)
    print(f"🎙️  Whisper STT API ({MODEL_SIZE} model) ishga tushmoqda...")
    print("="*60)
    print("📍 API manzil: http://localhost:8000")
    print("📚 Dokumentatsiya: http://localhost:8000/docs")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
