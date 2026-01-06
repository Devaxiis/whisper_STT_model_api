# Whisper Model Sifatini Yaxshilash

## 🔧 Muammo: Model yomon transkripsiya qilyapti

### ✅ Yechimlar:

## 1. KATTAROQ MODEL ISHLATISH (Eng Samarali)

**api_improved.py** da `MODEL_SIZE` ni o'zgartiring:

```python
MODEL_SIZE = "medium"  # small o'rniga
```

### Model O'lchamlari va Sifat:

| Model  | Hajmi | Tezlik | Aniqlik | Tavsiya |
|--------|-------|--------|---------|---------|
| tiny   | 39 MB | Juda tez | Past | Test uchun |
| base   | 74 MB | Tez | O'rtacha | Mobil |
| small  | 244 MB | O'rtacha | Yaxshi | Odatiy |
| **medium** | **769 MB** | **Sekin** | **Juda yaxshi** | ⭐ **Tavsiya** |
| large  | 1550 MB | Juda sekin | Eng yaxshi | Professional |

---

## 2. TILNI ANIQ BELGILASH

**Mobil ilovadan request yuborish:**

```dart
// Flutter/Dart
request.fields['language'] = 'uz';  // O'zbek tili
```

```kotlin
// Android
.addFormDataPart("language", "uz")
```

```swift
// iOS
data.append("Content-Disposition: form-data; name=\"language\"\r\n\r\nuz\r\n".data(using: .utf8)!)
```

---

## 3. AUDIO SIFATINI YAXSHILASH

### Audio Talablar:

- **Shovqinsiz muhit** - fonda shovqin bo'lmasin
- **To'g'ri mikrofon** - telefon mikrofonidan foydananing
- **Yaxshi tovush** - baland va aniq gapiring
- **Format:** WAV (eng yaxshi), M4A, yoki MP3

### Audio Sifatini Tekshirish:

```python
import librosa
import soundfile as sf
import noisereduce as nr

# Shovqinni tozalash
audio, sr = librosa.load("audio.mp3", sr=16000)
reduced_noise = nr.reduce_noise(y=audio, sr=sr)
sf.write("clean_audio.wav", reduced_noise, sr)
```

---

## 4. INITIAL PROMPT QOШISH

**api_improved.py** da avtomatik qo'shiladi:

```python
# O'zbek tili uchun
initial_prompt = "Ushbu audio o'zbek tilida. Matn to'g'ri imlo va tinish belgilari bilan yoziladi."

# Rus tili uchun
initial_prompt = "Это аудио на русском языке. Текст написан с правильной орфографией и пунктуацией."
```

Yoki mobil ilovadan o'zingiz yuboring:

```dart
request.fields['initial_prompt'] = 'Ushbu audio o\'zbek tilida';
```

---

## 5. YANGILANGAN API NI ISHLATISH

### Serverni to'xtatish:
```bash
# Terminada Ctrl+C bosing
```

### Yangi API ni ishga tushirish:
```bash
cd /Users/devaxis/StudioProjects/stt_model
.venv/bin/python api_improved.py
```

### Model yuklanadi (birinchi marta):
- **medium model:** ~769 MB (5-10 daqiqa)
- **large model:** ~1550 MB (10-15 daqiqa)

---

## 6. MOBIL ILOVADAN YAXSHIROQ FOYDALANISH

### Flutter/Dart To'liq Misol:

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';

Future<String?> transcribeWithBestQuality(File audioFile) async {
  var request = http.MultipartRequest(
    'POST',
    Uri.parse('http://YOUR_IP:8000/transcribe'),
  );
  
  // Audio faylni qo'shish
  request.files.add(
    await http.MultipartFile.fromPath('file', audioFile.path),
  );
  
  // MUHIM: Tilni aniq belgilash
  request.fields['language'] = 'uz';  // yoki 'ru', 'en'
  
  // MUHIM: Initial prompt qo'shish
  request.fields['initial_prompt'] = 
    'Ushbu audio o\'zbek tilida. Matn to\'g\'ri yoziladi.';
  
  var response = await request.send();
  
  if (response.statusCode == 200) {
    var responseData = await response.stream.bytesToString();
    var jsonData = json.decode(responseData);
    return jsonData['text'];
  }
  
  return null;
}
```

---

## 7. AUDIO RECORDING SOZLAMALARI (MOBIL ILOVA)

### Flutter uchun (audio_recorder paket):

```dart
import 'package:record/record.dart';

final recorder = AudioRecorder();

// Yaxshi sifatli yozish
await recorder.start(
  const RecordConfig(
    encoder: AudioEncoder.wav,  // WAV format - eng yaxshi
    sampleRate: 16000,          // 16kHz - Whisper uchun optimal
    bitRate: 128000,            // Yaxshi sifat
    numChannels: 1,             // Mono
  ),
  path: 'audio.wav',
);
```

### Android uchun:

```kotlin
val recorder = MediaRecorder().apply {
    setAudioSource(MediaRecorder.AudioSource.MIC)
    setOutputFormat(MediaRecorder.OutputFormat.THREE_GPP)
    setAudioEncoder(MediaRecorder.AudioEncoder.AMR_WB) // Yaxshi sifat
    setAudioSamplingRate(16000)
    setAudioEncodingBitRate(128000)
    setOutputFile(outputFile)
}
```

---

## 8. TEST QILISH

### 1. Yangi API ni ishga tushiring:
```bash
.venv/bin/python api_improved.py
```

### 2. cURL orqali test:
```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@audio.mp3" \
  -F "language=uz"
```

### 3. Natijani tekshiring

---

## 🎯 TAVSIYALAR

### Eng Yaxshi Natija uchun:

1. ✅ **medium** yoki **large** model ishlating
2. ✅ Tilni aniq belgilang (`language=uz`)
3. ✅ Initial prompt qo'shing
4. ✅ Shovqinsiz muhitda audio yozib oling
5. ✅ WAV yoki M4A formatdan foydalaning
6. ✅ 16kHz sample rate ishlatilng

### Agar hali ham yomon ishlasa:

- **large** modelga o'ting
- Audio shovqinni tozalang
- Mikrofondan to'g'ri foydalaning
- Aniq va baland gapiring

---

## 📊 Model Taqqoslash

**Bir xil audio uchun:**

| Model | Natija Misoli |
|-------|---------------|
| tiny  | "slom lykm mnda yxsh" ❌ |
| small | "salom lekin menda yaxshi" ⚠️ |
| **medium** | **"Assalomu alaykum, menda hammasi yaxshi"** ✅ |
| large | "Assalomu alaykum, menda hammasi juda yaxshi" ✅✅ |

---

## 🚀 TEZKOR BOSHLASH

1. API ni to'xtatish: `Ctrl+C`
2. Yangi API: `.venv/bin/python api_improved.py`
3. Model yuklanishi kutish
4. Mobil ilovadan test qilish

Model o'zgarishi sezilarli darajada yaxshilaydi! 🎉
