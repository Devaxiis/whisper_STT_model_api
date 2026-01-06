# Mobil Ilovadan API ga Ulanish Muammolari

## ❌ Muammo: Client Exception

### Sabablari:

1. **localhost ishlatilmoqda** - Mobil ilovadan ishlamaydi
2. **CORS muammosi** - API CORS ni qo'llab-quvvatlamaydi
3. **Network muammosi** - Mobil va kompyuter bir tarmoqda emas
4. **Firewall** - 8000 port yopiq

---

## ✅ YECHIM 1: CORS qo'shildi

Yangilangan `api_improved.py` da CORS qo'shildi. 

**Serverni qayta ishga tushiring:**

```bash
# Ctrl+C bosib to'xtating
# Qayta ishga tushiring:
.venv/bin/python api_improved.py
```

---

## ✅ YECHIM 2: To'g'ri IP Manzilni Ishlating

### ❌ NOTO'G'RI (ishlamaydi):
```dart
final baseUrl = 'http://localhost:8000';
```

### ✅ TO'G'RI:

**1. Kompyuter IP manzilini aniqlang:**

```bash
# macOS/Linux
ifconfig | grep "inet " | grep -v 127.0.0.1

# Yoki
ipconfig getifaddr en0   # WiFi
ipconfig getifaddr en1   # Ethernet
```

**Natija:** Masalan `192.168.1.100`

**2. Mobil ilovada ishlatish:**

```dart
final baseUrl = 'http://192.168.1.100:8000';  // O'z IP ni yozing
```

---

## ✅ YECHIM 3: Bir WiFi Tarmoqda Bo'lish

- Mobil va kompyuter **bir xil WiFi** ga ulangan bo'lishi kerak
- Mobile Data o'chirilgan bo'lishi kerak
- VPN o'chirilgan bo'lishi kerak

---

## ✅ YECHIM 4: Firewall Sozlamalari (macOS)

```bash
# 8000 portni ochish
# System Settings > Network > Firewall
# Yoki:
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /usr/local/bin/python3
```

---

## 🧪 TEST QILISH

### 1. API Ishlayotganini Tekshirish

**Kompyuterda:**
```bash
curl http://localhost:8000/health
```

**Mobil tarmoqdan:**
```bash
curl http://192.168.1.100:8000/health
```

Agar ikkinchisi ishlamasa - network yoki firewall muammosi.

---

### 2. Flutter/Dart Test Kodi

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';

class WhisperAPI {
  // MUHIM: localhost emas, kompyuter IP ni ishlating
  final String baseUrl = 'http://192.168.1.100:8000';
  
  // Health check
  Future<bool> checkConnection() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/health'),
      ).timeout(const Duration(seconds: 5));
      
      print('Status code: ${response.statusCode}');
      print('Response: ${response.body}');
      
      return response.statusCode == 200;
    } catch (e) {
      print('Connection error: $e');
      return false;
    }
  }
  
  // Audio transkripsiya
  Future<String?> transcribe(File audioFile, {String language = 'uz'}) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/transcribe'),
      );
      
      // Audio fayl
      request.files.add(
        await http.MultipartFile.fromPath(
          'file',
          audioFile.path,
        ),
      );
      
      // Til
      request.fields['language'] = language;
      
      // Timeout qo'shish
      final response = await request.send().timeout(
        const Duration(seconds: 60),
      );
      
      if (response.statusCode == 200) {
        final responseData = await response.stream.bytesToString();
        final jsonData = json.decode(responseData);
        return jsonData['text'];
      } else {
        print('Error: ${response.statusCode}');
        final responseData = await response.stream.bytesToString();
        print('Response: $responseData');
        return null;
      }
    } on SocketException catch (e) {
      print('Network error: $e');
      print('Kompyuter va mobil bir WiFi da emasmi?');
      print('IP manzil to\'g\'ri: $baseUrl');
      return null;
    } on TimeoutException catch (e) {
      print('Timeout: $e');
      return null;
    } catch (e) {
      print('Error: $e');
      return null;
    }
  }
}

// Ishlatish
void main() async {
  final api = WhisperAPI();
  
  // 1. Connection test
  print('Testing connection...');
  bool connected = await api.checkConnection();
  
  if (connected) {
    print('✅ Connected!');
    
    // 2. Audio transkripsiya
    File audioFile = File('/path/to/audio.m4a');
    String? text = await api.transcribe(audioFile, language: 'uz');
    
    if (text != null) {
      print('✅ Transkripsiya: $text');
    } else {
      print('❌ Transkripsiya xatolik');
    }
  } else {
    print('❌ Connection failed!');
    print('Tekshiring:');
    print('1. API server ishlayaptimi?');
    print('2. IP manzil to\'g\'rimi?');
    print('3. Bir WiFi dami?');
  }
}
```

---

## 🔧 ANDROID MANIFEST (Android uchun)

**android/app/src/main/AndroidManifest.xml:**

```xml
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <!-- Internet ruxsati -->
    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
    
    <application
        android:usesCleartextTraffic="true">
        <!-- Qolgan kodlar -->
    </application>
</manifest>
```

**android:usesCleartextTraffic="true"** - HTTP (HTTPS emas) ga ruxsat

---

## 🔧 iOS Info.plist (iOS uchun)

**ios/Runner/Info.plist:**

```xml
<key>NSAppTransportSecurity</key>
<dict>
    <key>NSAllowsArbitraryLoads</key>
    <true/>
</dict>
```

---

## 📊 DEBUGLASH

### Flutter Developer Tools

```dart
// Log qo'shish
import 'dart:developer' as developer;

developer.log('Request URL: $baseUrl/transcribe');
developer.log('File path: ${audioFile.path}');
```

### API Loglarini Ko'rish

Terminal da API ishga tushirilganda barcha requestlar ko'rinadi:

```
INFO: 192.168.1.50:12345 - "POST /transcribe HTTP/1.1" 200 OK
```

Agar mobildan request kelsa, IP va status code ko'rinadi.

---

## 🎯 TEZKOR TEKSHIRISH

### 1. API Ishlamoqdami?
```bash
curl http://localhost:8000/health
# Natija: {"status":"ok","model":"medium"}
```

### 2. IP To'g'rimi?
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
# Natija: inet 192.168.1.100
```

### 3. Tarmoqdan Kirib Olish Mumkinmi?
```bash
# Boshqa qurilmadan yoki mobil browserdan:
http://192.168.1.100:8000/docs
```

Agar browser ochilsa - API ishlayapti, kod muammosi.
Agar ochilmasa - network/firewall muammosi.

---

## 🚀 FULL EXAMPLE (Flutter)

```dart
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';
import 'package:file_picker/file_picker.dart';

class WhisperSTTPage extends StatefulWidget {
  @override
  _WhisperSTTPageState createState() => _WhisperSTTPageState();
}

class _WhisperSTTPageState extends State<WhisperSTTPage> {
  final String apiUrl = 'http://192.168.1.100:8000'; // O'z IP ni yozing
  String result = '';
  bool isLoading = false;
  
  Future<void> pickAndTranscribe() async {
    // 1. Faylni tanlash
    FilePickerResult? pickerResult = await FilePicker.platform.pickFiles(
      type: FileType.audio,
    );
    
    if (pickerResult == null) return;
    
    setState(() {
      isLoading = true;
      result = 'Transkripsiya qilinmoqda...';
    });
    
    try {
      // 2. Request tayyorlash
      File audioFile = File(pickerResult.files.single.path!);
      
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$apiUrl/transcribe'),
      );
      
      request.files.add(
        await http.MultipartFile.fromPath('file', audioFile.path),
      );
      request.fields['language'] = 'uz';
      
      // 3. Request yuborish
      var response = await request.send().timeout(
        const Duration(seconds: 60),
      );
      
      // 4. Javobni olish
      if (response.statusCode == 200) {
        var responseData = await response.stream.bytesToString();
        var jsonData = json.decode(responseData);
        
        setState(() {
          result = jsonData['text'];
          isLoading = false;
        });
      } else {
        setState(() {
          result = 'Xatolik: ${response.statusCode}';
          isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        result = 'Xatolik: $e';
        isLoading = false;
      });
    }
  }
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Whisper STT')),
      body: Padding(
        padding: EdgeInsets.all(16),
        child: Column(
          children: [
            ElevatedButton(
              onPressed: isLoading ? null : pickAndTranscribe,
              child: Text('Audio Tanlash va Transkripsiya'),
            ),
            SizedBox(height: 20),
            if (isLoading)
              CircularProgressIndicator()
            else
              Text(result, style: TextStyle(fontSize: 16)),
          ],
        ),
      ),
    );
  }
}
```

---

## ✅ YAKUNIY CHECKLIST

- [ ] API ga CORS qo'shildi
- [ ] API server ishga tushirildi
- [ ] Kompyuter IP manzili aniqlandi
- [ ] Mobil ilovada to'g'ri IP ishlatilmoqda (localhost emas)
- [ ] Mobil va kompyuter bir WiFi da
- [ ] Android Manifest / iOS Info.plist sozlandi
- [ ] Firewall ochiq
- [ ] Browser orqali test qilindi
- [ ] Health check ishlaydi

Barchasi tayyor bo'lsa - mobil ilovadan ishlashi kerak! 🎉
