# Whisper STT Loyihasi

OpenAI Whisper (small model) yordamida audio fayllarni matnga o'giradigan Python dastur va REST API.

## O'rnatish

1. Virtual environment yarating:
```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
```

2. Kerakli kutubxonalarni o'rnating:
```bash
pip install -r requirements.txt
```

3. FFmpeg o'rnating (agar o'rnatilmagan bo'lsa):
```bash
brew install ffmpeg  # macOS
```

## Ishlatish

1. Audio faylni loyiha papkasiga qo'shing (masalan: `audio.mp3`)

2. Dasturni ishga tushiring:
```bash
python main.py
```

3. Natija konsolda ko'rsatiladi va `transcription.txt` fayliga saqlanadi.

## Whisper Modellari

- **tiny**: Eng tez, lekin kamroq aniq
- **base**: Tez va o'rtacha aniq
- **small**: Yaxshi balans (tavsiya etiladi) ✓
- **medium**: Aniqroq, lekin sekinroq
- **large**: Eng aniq, lekin eng sekin

## Qo'llab-quvvatlanadigan formatlar

MP3, WAV, M4A, FLAC va boshqa audio formatlar.

## REST API

### API ni ishga tushirish

```bash
python api.py
```

API `http://localhost:8000` manzilida ishga tushadi.

### API Dokumentatsiya

Brauzerda oching: `http://localhost:8000/docs`

### API Endpointlar

#### 1. Health Check
```bash
GET /health
```

#### 2. Oddiy Transkripsiya
```bash
POST /transcribe
```
Audio faylni yuklang va matnini oling.

#### 3. Vaqt Belgilari Bilan
```bash
POST /transcribe/with-timestamps
```
Har bir segment uchun boshlanish va tugash vaqtlari bilan.

#### 4. Tarjima (Ingliz tiliga)
```bash
POST /transcribe/translate
```
Audio faylni ingliz tiliga tarjima qiladi.

### cURL Misollari

```bash
# Oddiy transkripsiya
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@audio.mp3"

# Til belgilab
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@audio.mp3" \
  -F "language=uz"

# Vaqt belgilari bilan
curl -X POST "http://localhost:8000/transcribe/with-timestamps" \
  -F "file=@audio.mp3"
```

### Python bilan test

```bash
python test_api.py
```
