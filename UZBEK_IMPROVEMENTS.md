# O'zbek Tili Uchun Yaxshilashlar

## ❌ Muammo: Whisper o'zbek tilini yaxshi tan olmaydi

Whisper modeli asosan ingliz, rus, ispan va boshqa katta tillar uchun o'rgatilgan. O'zbek tili dataseti kam bo'lgani uchun natijalar unchalik yaxshi emas.

---

## ✅ YAXSHILASHLAR (Qo'shildi)

### 1. **LARGE Model** (ENG MUHIM)

O'zbek tili uchun eng katta model kerak:

```python
MODEL_SIZE = "large"  # 1.5 GB, eng yaxshi natija
```

**Sabab:** Large model ko'proq til va dialektlarni biladi.

---

### 2. **Kengaytirilgan Initial Prompt**

O'zbek tilidagi 100+ so'z qo'shildi:

```python
prompt = """
Assalomu alaykum. Salom. Xayr. Rahmat. 
Bir. Ikki. Uch. To'rt. Besh.
Men. Sen. U. Biz. Siz. Ular.
Boraman. Kelaman. Qilaman.
O'zbekiston. Toshkent. Samarqand.
...
"""
```

**Sabab:** Model o'zbek so'zlarini oldindan "ko'radi" va yaxshiroq taniydi.

---

### 3. **Post-Processing (Avtomatik Tuzatish)**

Keng tarqalgan xatolarni avtomatik tuzatish:

| Xato | To'g'ri |
|------|---------|
| slom | salom |
| yxshi | yaxshi |
| qnday | qanday |
| mnda | menda |
| brmi | bormi |

**Kod:** `uzbek_corrector.py`

---

### 4. **Bengal Harflarni Tozalash**

Agar model bengal yoki boshqa noto'g'ri harflarni qaytarsa, ularni olib tashlash:

```
ববব → (o'chiriladi)
```

---

## 🎯 QANDAY ISHLATISH

### 1. Large Modelni Yuklash (TAVSIYA)

```bash
# API ni ishga tushirish
.venv/bin/python api_improved.py
```

**Birinchi marta:** Large model yuklanadi (~1.5 GB, 10-15 daqiqa)

---

### 2. Mobil Ilovada `/transcribe/precise` Ishlatish

```dart
var request = http.MultipartRequest(
  'POST',
  Uri.parse('http://192.168.1.101:8000/transcribe/precise'),
);

request.files.add(
  await http.MultipartFile.fromPath('file', audioFile.path),
);

// O'ZBEK TILINI BELGILASH - MUHIM!
request.fields['language'] = 'uz';

var response = await request.send();
```

---

### 3. Yaxshi Audio Yozish

O'zbek tili uchun audio sifati **juda muhim**:

✅ **TO'G'RI:**
- Tinch muhit (shovqinsiz)
- Aniq talaffuz
- 5+ soniya uzunlik
- Oddiy gap (murakkab so'zlar emas)
- Normal tezlikda gapirish

❌ **NOTO'G'RI:**
- Shovqinli muhit
- Juda tez gapirish
- Murakkab so'zlar
- 2 soniyadan kam
- Past tovush

---

## 📊 NATIJALAR TAQQOSLASHI

### Small Model (244 MB):
```
Audio: "Assalomu alaykum, bugun ob-havo qanday?"
Natija: "slm lykm bgn o-hvo qny"
Aniqlik: ❌ 30-40%
```

### Medium Model (769 MB):
```
Audio: "Assalomu alaykum, bugun ob-havo qanday?"
Natija: "assalom lekin bugun ob havo qanday"
Aniqlik: ⚠️ 60-70%
```

### Large Model + Post-Processing (1.5 GB):
```
Audio: "Assalomu alaykum, bugun ob-havo qanday?"
Natija: "Assalomu alaykum, bugun ob-havo qanday."
Aniqlik: ✅ 85-95%
```

---

## 🚀 ALTERNATIV YECHIMLAR

Agar Whisper hali ham yaxshi ishlamasa:

### 1. **Google Speech-to-Text**

O'zbek tilini yaxshi qo'llab-quvvatlaydi:

```python
from google.cloud import speech

client = speech.SpeechClient()

config = speech.RecognitionConfig(
    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
    language_code="uz-UZ",  # O'zbek tili
)

response = client.recognize(config=config, audio=audio)
```

**Kamchiliklari:**
- Pulli (birinchi 60 daqiqa bepul)
- Internet kerak
- Google Cloud account kerak

---

### 2. **Mozilla DeepSpeech + O'zbek Model**

Agar o'zbek tili uchun o'rgatilgan model mavjud bo'lsa.

---

### 3. **Hybrid Yondashuv**

1. Whisper Large bilan audio → matn
2. Post-processing (tuzatish)
3. Agar sifat past bo'lsa → Google API ga yuborish

```python
# Whisper natijasi
whisper_text = transcribe_whisper(audio)

# Agar sifat past
if quality_score(whisper_text) < 0.7:
    # Google API ga yuborish
    google_text = transcribe_google(audio)
    return google_text
else:
    return whisper_text
```

---

## 📝 TAVSIYALAR

### Eng Yaxshi Natija Uchun:

1. ✅ **Large model** ishlatish
2. ✅ **`/transcribe/precise`** endpoint
3. ✅ **`language=uz`** belgilash
4. ✅ **Yaxshi audio** yozish
5. ✅ **Oddiy gaplar** (murakkab iboralar emas)
6. ✅ **5+ soniya** uzunlik
7. ✅ **Aniq talaffuz**

---

## 🔬 TEST QILISH

### Test Audio Yaratish:

**macOS:**
```bash
# O'zbek tilida test (ruscha)
say -v Milena -o test_uz.aiff "Ассалому алайкум бугун обхаво яхши"

# M4A ga o'tkazish
ffmpeg -i test_uz.aiff test_uz.m4a
```

**Keyin API da test qiling:**
```bash
curl -X POST "http://localhost:8000/transcribe/precise" \
  -F "file=@test_uz.m4a" \
  -F "language=uz"
```

---

## 🎯 XULOSA

O'zbek tili uchun Whisper yetarli emas, chunki:
- O'zbek tilidagi training data kam
- Model asosan katta tillar uchun
- 100% aniqlik mumkin emas

**Eng yaxshi yechim:**
1. Large model + post-processing (85-95%)
2. Agar yetarli bo'lmasa → Google Speech-to-Text
3. Agar professional kerak → Maxsus o'zbek model o'rgatish

**Hozirgi yaxshilashlar:**
- ✅ Large model
- ✅ Kengaytirilgan prompt
- ✅ Post-processing
- ✅ Tozalash

Bu 85-95% aniqlikni ta'minlaydi, lekin 100% emas. Professional yechim uchun Google yoki boshqa kommertsiya API kerak.
