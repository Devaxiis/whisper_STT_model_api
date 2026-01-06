# Mobil Ilova Integratsiyasi

## API Hozir Speech-to-Text Sifatida Ishlaydi ✅

### Qanday Ishlaydi?

1. **Mobil ilovadan audio yuboring** (mp3, wav, m4a, flac)
2. **API matn qaytaradi** (speech → text)

---

## Mobil Ilovaga Ulash

### 🔧 Server Sozlamalari

1. **Kompyuteringiz IP manzilini aniqlang:**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

2. **API ni ishga tushiring:**
```bash
python api.py
```

3. **Mobil ilovada API URL:**
```
http://SIZNING_IP:8000/transcribe
```
Masalan: `http://192.168.1.100:8000/transcribe`

---

## 📱 Flutter/Dart Kodi

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';

class WhisperSTT {
  final String baseUrl = 'http://192.168.1.100:8000'; // O'z IP ni yozing
  
  // Audio faylni transkripsiya qilish
  Future<String?> transcribeAudio(File audioFile, {String? language}) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/transcribe'),
      );
      
      // Audio faylni qo'shish
      request.files.add(
        await http.MultipartFile.fromPath('file', audioFile.path),
      );
      
      // Til parametri (ixtiyoriy)
      if (language != null) {
        request.fields['language'] = language; // 'uz', 'ru', 'en'
      }
      
      // Request yuborish
      var response = await request.send();
      
      if (response.statusCode == 200) {
        var responseData = await response.stream.bytesToString();
        var jsonData = json.decode(responseData);
        
        return jsonData['text']; // Transkripsiya qilingan matn
      } else {
        print('Xatolik: ${response.statusCode}');
        return null;
      }
    } catch (e) {
      print('Xatolik: $e');
      return null;
    }
  }
  
  // Vaqt belgilari bilan transkripsiya
  Future<Map<String, dynamic>?> transcribeWithTimestamps(File audioFile) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/transcribe/with-timestamps'),
      );
      
      request.files.add(
        await http.MultipartFile.fromPath('file', audioFile.path),
      );
      
      var response = await request.send();
      
      if (response.statusCode == 200) {
        var responseData = await response.stream.bytesToString();
        return json.decode(responseData);
      }
      return null;
    } catch (e) {
      print('Xatolik: $e');
      return null;
    }
  }
  
  // API ishlayotganini tekshirish
  Future<bool> checkHealth() async {
    try {
      var response = await http.get(Uri.parse('$baseUrl/health'));
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }
}

// Ishlatish misoli
void main() async {
  var stt = WhisperSTT();
  
  // Health check
  bool isHealthy = await stt.checkHealth();
  print('API ishlayaptimi: $isHealthy');
  
  // Audio faylni transkripsiya qilish
  File audioFile = File('/path/to/audio.m4a');
  String? text = await stt.transcribeAudio(audioFile, language: 'uz');
  
  if (text != null) {
    print('Transkripsiya: $text');
  }
}
```

---

## 📱 Kotlin/Android Kodi

```kotlin
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.RequestBody.Companion.asRequestBody
import org.json.JSONObject
import java.io.File
import java.io.IOException

class WhisperSTT {
    private val baseUrl = "http://192.168.1.100:8000" // O'z IP ni yozing
    private val client = OkHttpClient()
    
    // Audio faylni transkripsiya qilish
    fun transcribeAudio(
        audioFile: File,
        language: String? = null,
        callback: (String?) -> Unit
    ) {
        val requestBody = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart(
                "file",
                audioFile.name,
                audioFile.asRequestBody("audio/*".toMediaTypeOrNull())
            )
            .apply {
                language?.let { addFormDataPart("language", it) }
            }
            .build()
        
        val request = Request.Builder()
            .url("$baseUrl/transcribe")
            .post(requestBody)
            .build()
        
        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                callback(null)
            }
            
            override fun onResponse(call: Call, response: Response) {
                response.body?.let {
                    val jsonData = JSONObject(it.string())
                    val text = jsonData.getString("text")
                    callback(text)
                }
            }
        })
    }
    
    // API ishlayotganini tekshirish
    fun checkHealth(callback: (Boolean) -> Unit) {
        val request = Request.Builder()
            .url("$baseUrl/health")
            .build()
        
        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                callback(false)
            }
            
            override fun onResponse(call: Call, response: Response) {
                callback(response.isSuccessful)
            }
        })
    }
}

// Ishlatish misoli
fun main() {
    val stt = WhisperSTT()
    
    // Health check
    stt.checkHealth { isHealthy ->
        println("API ishlayaptimi: $isHealthy")
    }
    
    // Audio transkripsiya
    val audioFile = File("/path/to/audio.mp3")
    stt.transcribeAudio(audioFile, "uz") { text ->
        text?.let {
            println("Transkripsiya: $it")
        }
    }
}
```

---

## 📱 Swift/iOS Kodi

```swift
import Foundation

class WhisperSTT {
    let baseURL = "http://192.168.1.100:8000" // O'z IP ni yozing
    
    // Audio faylni transkripsiya qilish
    func transcribeAudio(
        audioURL: URL,
        language: String? = nil,
        completion: @escaping (String?) -> Void
    ) {
        guard let url = URL(string: "\(baseURL)/transcribe") else {
            completion(nil)
            return
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        
        let boundary = UUID().uuidString
        request.setValue(
            "multipart/form-data; boundary=\(boundary)",
            forHTTPHeaderField: "Content-Type"
        )
        
        var data = Data()
        
        // Audio fayl
        data.append("--\(boundary)\r\n".data(using: .utf8)!)
        data.append("Content-Disposition: form-data; name=\"file\"; filename=\"audio.m4a\"\r\n".data(using: .utf8)!)
        data.append("Content-Type: audio/m4a\r\n\r\n".data(using: .utf8)!)
        data.append(try! Data(contentsOf: audioURL))
        data.append("\r\n".data(using: .utf8)!)
        
        // Til parametri
        if let language = language {
            data.append("--\(boundary)\r\n".data(using: .utf8)!)
            data.append("Content-Disposition: form-data; name=\"language\"\r\n\r\n".data(using: .utf8)!)
            data.append("\(language)\r\n".data(using: .utf8)!)
        }
        
        data.append("--\(boundary)--\r\n".data(using: .utf8)!)
        request.httpBody = data
        
        URLSession.shared.dataTask(with: request) { data, response, error in
            guard let data = data,
                  let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let text = json["text"] as? String else {
                completion(nil)
                return
            }
            completion(text)
        }.resume()
    }
    
    // API ishlayotganini tekshirish
    func checkHealth(completion: @escaping (Bool) -> Void) {
        guard let url = URL(string: "\(baseURL)/health") else {
            completion(false)
            return
        }
        
        URLSession.shared.dataTask(with: url) { _, response, _ in
            let httpResponse = response as? HTTPURLResponse
            completion(httpResponse?.statusCode == 200)
        }.resume()
    }
}

// Ishlatish misoli
let stt = WhisperSTT()

// Health check
stt.checkHealth { isHealthy in
    print("API ishlayaptimi: \(isHealthy)")
}

// Audio transkripsiya
let audioURL = URL(fileURLWithPath: "/path/to/audio.m4a")
stt.transcribeAudio(audioURL: audioURL, language: "uz") { text in
    if let text = text {
        print("Transkripsiya: \(text)")
    }
}
```

---

## 🌐 Internet Orqali Deploy Qilish

### Option 1: ngrok (Tez test uchun)

```bash
# ngrok o'rnatish
brew install ngrok

# API ni ishga tushiring
python api.py

# Boshqa terminalda ngrok ishga tushiring
ngrok http 8000
```

ngrok sizga public URL beradi:
```
https://abc123.ngrok.io
```

Bu URL ni mobil ilovada ishlating.

### Option 2: Cloud Deploy (Production uchun)

- **Railway**: https://railway.app
- **Render**: https://render.com
- **DigitalOcean**: https://digitalocean.com
- **AWS/Google Cloud**

---

## ⚠️ Muhim Eslatmalar

1. **IP Manzil:** `localhost` mobil ilovadan ishlamaydi
2. **Network:** Mobil va server bir WiFi da bo'lishi kerak
3. **Firewall:** 8000 portni ochiq qiling
4. **Format:** mp3, wav, m4a, flac, ogg, webm
5. **Fayl hajmi:** Katta fayllar uchun timeout oshiring
6. **Til:** uz, ru, en, va boshqalar qo'llab-quvvatlanadi

---

## 📊 API Response Formati

```json
{
  "success": true,
  "text": "Bu audio faylning matn versiyasi",
  "language": "uz",
  "filename": "audio.mp3"
}
```

### Vaqt belgilari bilan:

```json
{
  "success": true,
  "text": "To'liq matn",
  "language": "uz",
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 3.5,
      "text": "Birinchi segment"
    },
    {
      "id": 1,
      "start": 3.5,
      "end": 7.2,
      "text": "Ikkinchi segment"
    }
  ],
  "filename": "audio.mp3"
}
```

---

## 🎯 Test Qilish

1. API ishga tushirish:
```bash
python api.py
```

2. Boshqa terminalda test:
```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@test_audio.mp3"
```

3. Mobil ilovadan test qiling!
