# Audio Test va Debug

Bu fayl audio muammolarini hal qilish uchun.

## ❌ Muammo: Noto'g'ri Matn

Natija:
```json
{
  "text": "ববববববববববববববব..."  // Noto'g'ri (bengal harflari)
}
```

---

## ✅ YECHIMLAR

### 1. TILNI ANIQ BELGILANG (ENG MUHIM!)

**Swagger UI da:**

POST `/transcribe` ni ochganda:
1. "Try it out" bosing
2. **language** maydoniga `uz` yozing
3. Audio faylni yuklang
4. "Execute" bosing

**Mobil ilovadan:**

```dart
request.fields['language'] = 'uz';  // MUHIM!
```

**cURL:**
```bash
curl -X POST "http://192.168.1.101:8000/transcribe" \
  -F "file=@audio.m4a" \
  -F "language=uz"
```

---

### 2. AUDIO SIFATINI TEKSHIRING

Muammo bo'lishi mumkin:
- ❌ Audio bo'sh (gapirish yo'q)
- ❌ Shovqin ko'p
- ❌ Juda qisqa (2 soniyadan kam)
- ❌ Juda past tovush
- ❌ Noto'g'ri format

**Yaxshi audio:**
- ✅ 3+ soniya uzunlik
- ✅ To'g'ri va aniq gapirish
- ✅ Shovqinsiz muhit
- ✅ Yetarlicha baland tovush
- ✅ WAV, M4A, yoki MP3 format

---

### 3. MOBIL ILOVADA TO'G'RI SOZLASH

#### Flutter/Dart - TO'LIQ MISOL:

```dart
import 'package:http/http.dart' as http;
import 'package:record/record.dart';
import 'dart:convert';
import 'dart:io';

class WhisperAPI {
  final String baseUrl = 'http://192.168.1.101:8000';
  
  // Audio yozish (YAXSHI SIFATLI)
  Future<String?> recordAudio() async {
    final recorder = AudioRecorder();
    
    // MUHIM SOZLAMALAR
    await recorder.start(
      const RecordConfig(
        encoder: AudioEncoder.aacLc,  // Yaxshi sifat
        sampleRate: 16000,            // Whisper uchun optimal
        bitRate: 128000,              // Yaxshi audio
        numChannels: 1,               // Mono
      ),
      path: '/path/to/audio.m4a',
    );
    
    // 3+ soniya gapiring
    await Future.delayed(Duration(seconds: 5));
    
    final path = await recorder.stop();
    return path;
  }
  
  // Transkripsiya (TO'G'RI)
  Future<Map<String, dynamic>?> transcribe(
    File audioFile, 
    {String language = 'uz'}  // DEFAULT til
  ) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/transcribe'),
      );
      
      // Audio fayl
      request.files.add(
        await http.MultipartFile.fromPath('file', audioFile.path),
      );
      
      // MUHIM: Tilni aniq belgilang
      request.fields['language'] = language;
      
      print('🎙️ Audio yuborilmoqda...');
      print('📝 Til: $language');
      
      final response = await request.send().timeout(
        const Duration(seconds: 120),  // Katta fayllar uchun
      );
      
      if (response.statusCode == 200) {
        final responseData = await response.stream.bytesToString();
        final jsonData = json.decode(responseData);
        
        print('✅ Transkripsiya: ${jsonData['text']}');
        print('🌍 Til: ${jsonData['language']}');
        
        return jsonData;
      } else {
        print('❌ Xatolik: ${response.statusCode}');
        return null;
      }
    } catch (e) {
      print('❌ Exception: $e');
      return null;
    }
  }
}

// ISHLATISH
void main() async {
  final api = WhisperAPI();
  
  // 1. Audio yozish
  String? audioPath = await api.recordAudio();
  
  if (audioPath != null) {
    // 2. Transkripsiya
    File audioFile = File(audioPath);
    
    // O'zbek tili uchun
    var result = await api.transcribe(audioFile, language: 'uz');
    
    if (result != null) {
      print('Natija: ${result['text']}');
    }
  }
}
```

---

### 4. SWAGGER DA TO'G'RI TEST QILISH

#### Qadam-qadam:

1. **Swagger UI ochish:**
   ```
   http://localhost:8000/docs
   ```

2. **POST /transcribe ni ochish**

3. **"Try it out" bosish**

4. **Parametrlarni to'ldirish:**
   - `file`: Audio faylni tanlash (Browse tugmasi)
   - `language`: **uz** yozish (MUHIM!)
   - `initial_prompt`: (ixtiyoriy) "Salom, men gaplashyapman"

5. **"Execute" bosish**

6. **Natijani ko'rish:**
   ```json
   {
     "success": true,
     "text": "To'g'ri o'zbek matn",
     "language": "uz",
     "filename": "audio.m4a",
     "model": "medium"
   }
   ```

---

### 5. AUDIO TEST FAYL YARATISH

Test uchun qisqa audio yarating:

**macOS:**
```bash
# 5 soniya ovozli audio
say -o test_audio.aiff "Salom, bu test audio. Men hozir o'zbek tilida gaplashyapman."

# AIFF ni M4A ga o'tkazish
ffmpeg -i test_audio.aiff test_audio.m4a
```

Keyin bu faylni Swagger da test qiling.

---

### 6. LOGLARNI TEKSHIRISH

API ishga tushirilganda terminal da ko'ring:

```
🎙️ Transkripsiya boshlanmoqda: audio.m4a
📝 Til: uz
✅ Transkripsiya tugadi
🌍 Aniqlangan til: uz
📄 Matn uzunligi: 45 belgi
```

Agar:
- `Til: uz` bo'lmasa - til berilmagan
- `Matn uzunligi: 0` - audio bo'sh
- `Til: bn` (bengal) - noto'g'ri til aniqlangan

---

### 7. KENG TARQALGAN XATOLAR

| Xato | Sabab | Yechim |
|------|-------|--------|
| Bengali harflar | Til berilmagan | `language=uz` qo'shing |
| Bo'sh matn | Audio bo'sh | Uzunroq audio yozing |
| Shovqin | Mikrofon yomon | To'g'ri muhitda yozing |
| Timeout | Audio juda katta | Timeout oshiring |

---

### 8. OPTIMAL SOZLAMALAR

**Mobil Ilova - Audio Recording:**

```dart
RecordConfig(
  encoder: AudioEncoder.aacLc,   // ✅ Yaxshi
  sampleRate: 16000,             // ✅ Whisper optimal
  bitRate: 128000,               // ✅ Yaxshi sifat
  numChannels: 1,                // ✅ Mono (stereo emas)
)
```

**API Request:**

```dart
request.fields['language'] = 'uz';           // ✅ MUHIM
request.fields['initial_prompt'] = 'Salom'; // ✅ Yaxshilaydi
```

---

## 🎯 TEZKOR YECHIM

1. **Serverni qayta ishga tushiring** (yangilangan kod bilan)
2. **Swagger da test qiling** (`language=uz` bilan)
3. **Mobil ilovada `language=uz` qo'shing**
4. **3+ soniya aniq gapiring**
5. **Loglarni tekshiring**

---

## ✅ TO'G'RI NATIJA

Agar hammasi to'g'ri bo'lsa:

```json
{
  "success": true,
  "text": "Assalomu alaykum, men hozir audio testini o'tkazmoqdaman",
  "language": "uz",
  "filename": "audio.m4a",
  "model": "medium",
  "warning": null
}
```

Agar hali ham muammo bo'lsa - audio faylni tekshiring! 🎙️
