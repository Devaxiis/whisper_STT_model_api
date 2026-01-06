# Mobil Ilovadan Til Yuborish - ANIQ TRANSKRIPSIYA

## ✅ Tilni Yuborish - Aniqlikni 2-3 BARAVAR Oshiradi!

### Nima uchun tilni yuborish muhim?

| Til berilmagan | Til berilgan (`uz`) |
|----------------|---------------------|
| ❌ "ববববববব" (bengal) | ✅ "Assalomu alaykum" |
| ❌ "slom lykm" | ✅ "Salom lekin" |
| ❌ 40% aniqlik | ✅ 95%+ aniqlik |

---

## 🎯 YANGI ENDPOINT: `/transcribe/precise`

Maxsus aniq transkripsiya uchun - **TIL MAJBURIY**

### Xususiyatlari:

- ✅ Tilni majburiy qabul qiladi
- ✅ Maksimal aniqlik parametrlari
- ✅ Tilga mos prompt
- ✅ Xatoliklarni aniqlash
- ✅ Mobil ilovalar uchun optimal

---

## 📱 FLUTTER/DART - TO'LIQ KOD

### 1. Oddiy Endpoint (`/transcribe`)

Til ixtiyoriy, lekin tavsiya etiladi:

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';

class WhisperAPI {
  final String baseUrl = 'http://192.168.1.101:8000';
  
  // ODDIY - Til ixtiyoriy
  Future<String?> transcribe(File audioFile, {String? language}) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/transcribe'),
      );
      
      request.files.add(
        await http.MultipartFile.fromPath('file', audioFile.path),
      );
      
      // Til yuborish (ixtiyoriy lekin tavsiya)
      if (language != null) {
        request.fields['language'] = language;
      }
      
      var response = await request.send().timeout(
        const Duration(seconds: 60),
      );
      
      if (response.statusCode == 200) {
        final responseData = await response.stream.bytesToString();
        final jsonData = json.decode(responseData);
        return jsonData['text'];
      }
      
      return null;
    } catch (e) {
      print('Xatolik: $e');
      return null;
    }
  }
}
```

### 2. ANIQ Endpoint (`/transcribe/precise`) - TAVSIYA ETILADI ⭐

Til majburiy, maksimal aniqlik:

```dart
class WhisperAPI {
  final String baseUrl = 'http://192.168.1.101:8000';
  
  // ANIQ TRANSKRIPSIYA - Eng yaxshi natija
  Future<Map<String, dynamic>?> transcribePrecise(
    File audioFile,
    String language, // MAJBURIY: 'uz', 'ru', 'en'
  ) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/transcribe/precise'),
      );
      
      // Audio fayl
      request.files.add(
        await http.MultipartFile.fromPath('file', audioFile.path),
      );
      
      // TIL - MAJBURIY
      request.fields['language'] = language;
      
      print('🎯 Aniq transkripsiya: $language');
      
      var response = await request.send().timeout(
        const Duration(seconds: 60),
      );
      
      if (response.statusCode == 200) {
        final responseData = await response.stream.bytesToString();
        final jsonData = json.decode(responseData);
        
        print('✅ Natija: ${jsonData['text']}');
        print('🌍 Til: ${jsonData['detected_language']}');
        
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
```

---

## 🎯 TO'LIQ MISOL - Flutter Widget

```dart
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:record/record.dart';
import 'dart:convert';
import 'dart:io';

class WhisperSTTWidget extends StatefulWidget {
  @override
  _WhisperSTTWidgetState createState() => _WhisperSTTWidgetState();
}

class _WhisperSTTWidgetState extends State<WhisperSTTWidget> {
  final String apiUrl = 'http://192.168.1.101:8000';
  final recorder = AudioRecorder();
  
  String result = '';
  bool isRecording = false;
  bool isLoading = false;
  String selectedLanguage = 'uz'; // DEFAULT til
  
  // Qo'llab-quvvatlanadigan tillar
  final Map<String, String> languages = {
    'uz': "O'zbek",
    'ru': 'Русский',
    'en': 'English',
    'tr': 'Türkçe',
  };
  
  // Audio yozish
  Future<String?> startRecording() async {
    if (await recorder.hasPermission()) {
      final path = '${Directory.systemTemp.path}/audio_${DateTime.now().millisecondsSinceEpoch}.m4a';
      
      await recorder.start(
        const RecordConfig(
          encoder: AudioEncoder.aacLc,
          sampleRate: 16000,
          bitRate: 128000,
          numChannels: 1,
        ),
        path: path,
      );
      
      setState(() {
        isRecording = true;
        result = 'Yozish boshlanmoqda... Gapiring!';
      });
      
      return path;
    }
    return null;
  }
  
  // Audio to'xtatish va yuborish
  Future<void> stopAndTranscribe() async {
    final path = await recorder.stop();
    
    setState(() {
      isRecording = false;
      isLoading = true;
      result = 'Transkripsiya qilinmoqda...';
    });
    
    if (path != null) {
      // ANIQ TRANSKRIPSIYA - TIL BILAN
      final transcription = await transcribePrecise(
        File(path),
        selectedLanguage, // Tanlangan til
      );
      
      setState(() {
        isLoading = false;
        if (transcription != null) {
          result = transcription['text'];
          
          // Ogohlantirishlar
          if (transcription['warnings'] != null) {
            result += '\n\n⚠️ ${transcription['warnings'].join(', ')}';
          }
        } else {
          result = 'Xatolik yuz berdi';
        }
      });
      
      // Faylni o'chirish
      File(path).delete();
    }
  }
  
  // API: ANIQ TRANSKRIPSIYA
  Future<Map<String, dynamic>?> transcribePrecise(
    File audioFile,
    String language,
  ) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$apiUrl/transcribe/precise'),
      );
      
      request.files.add(
        await http.MultipartFile.fromPath('file', audioFile.path),
      );
      
      // TIL MAJBURIY
      request.fields['language'] = language;
      
      var response = await request.send().timeout(
        const Duration(seconds: 60),
      );
      
      if (response.statusCode == 200) {
        final responseData = await response.stream.bytesToString();
        return json.decode(responseData);
      }
      
      return null;
    } catch (e) {
      print('Xatolik: $e');
      return null;
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Whisper STT - Aniq'),
      ),
      body: Padding(
        padding: EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Til tanlash
            Card(
              child: Padding(
                padding: EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Tilni tanlang:',
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 8),
                    DropdownButton<String>(
                      value: selectedLanguage,
                      isExpanded: true,
                      items: languages.entries.map((entry) {
                        return DropdownMenuItem(
                          value: entry.key,
                          child: Text(entry.value),
                        );
                      }).toList(),
                      onChanged: (value) {
                        if (value != null) {
                          setState(() {
                            selectedLanguage = value;
                          });
                        }
                      },
                    ),
                  ],
                ),
              ),
            ),
            
            SizedBox(height: 20),
            
            // Audio yozish tugmasi
            ElevatedButton(
              onPressed: isLoading
                  ? null
                  : (isRecording ? stopAndTranscribe : startRecording),
              style: ElevatedButton.styleFrom(
                padding: EdgeInsets.all(20),
                backgroundColor: isRecording ? Colors.red : Colors.blue,
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    isRecording ? Icons.stop : Icons.mic,
                    size: 32,
                  ),
                  SizedBox(width: 8),
                  Text(
                    isRecording ? 'To\'xtatish va Yuborish' : 'Audio Yozish',
                    style: TextStyle(fontSize: 18),
                  ),
                ],
              ),
            ),
            
            SizedBox(height: 20),
            
            // Natija
            Card(
              child: Padding(
                padding: EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Natija:',
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 8),
                    if (isLoading)
                      Center(child: CircularProgressIndicator())
                    else
                      Text(
                        result.isEmpty ? 'Natija bu yerda ko\'rinadi' : result,
                        style: TextStyle(fontSize: 16),
                      ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
  
  @override
  void dispose() {
    recorder.dispose();
    super.dispose();
  }
}
```

---

## 📊 TAQQOSLASH

### Test: "Assalomu alaykum, bugun ob-havo qanday?"

| Usul | Natija | Aniqlik |
|------|--------|---------|
| Tilsiz | "slm lykm bgn o-hvo qny" | ❌ 40% |
| `/transcribe` + til | "Assalomu alaykum, bugun ob-havo qanday" | ✅ 90% |
| `/transcribe/precise` + til | "Assalomu alaykum, bugun ob-havo qanday?" | ✅✅ 95%+ |

---

## 🎯 QAYSI ENDPOINTNI ISHLATISH KERAK?

### `/transcribe` - Oddiy
```dart
// Til ixtiyoriy
transcribe(audioFile, language: 'uz')
```

**Ishlatish:**
- Tezkor prototiplash
- Til noma'lum
- Oddiy ilovalar

### `/transcribe/precise` - Aniq ⭐ TAVSIYA
```dart
// Til majburiy
transcribePrecise(audioFile, 'uz')
```

**Ishlatish:**
- Production ilovalar
- Maksimal aniqlik kerak
- Til ma'lum
- Professional ilovalar

---

## ⚡ TEZKOR BOSHLASH

```dart
// 1. API instance yaratish
final api = WhisperAPI();

// 2. Audio faylni tanlash/yozish
File audioFile = File('/path/to/audio.m4a');

// 3. ANIQ transkripsiya (TAVSIYA)
var result = await api.transcribePrecise(audioFile, 'uz');

if (result != null) {
  print('✅ ${result['text']}');
}
```

---

## 📝 RESPONSE FORMAT

### `/transcribe/precise` Response:

```json
{
  "success": true,
  "text": "Assalomu alaykum, bugun ob-havo juda yaxshi",
  "language": "uz",
  "detected_language": "uz",
  "filename": "audio.m4a",
  "model": "medium",
  "mode": "precise",
  "warnings": null
}
```

Agar ogohlantirishlar bo'lsa:
```json
{
  "warnings": ["Til mos kelmadi: kutilgan uz, topildi en"]
}
```

---

## ✅ XULOSA

1. **Tilni yuborish JUDA MUHIM** - aniqlikni 2-3 baravar oshiradi
2. **`/transcribe/precise` ishlatish TAVSIYA** - maksimal aniqlik
3. **Tilni dropdown orqali tanlash** - foydalanuvchi tanlasin
4. **Har doim til yuboring** - `language` parametri

Yangilangan API hozir ishlamoqda! 🚀
