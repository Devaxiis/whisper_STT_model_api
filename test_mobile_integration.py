import requests
import json

# API URL
API_URL = "http://localhost:8000"

def test_api():
    """API ishlayotganini test qilish"""
    
    print("="*60)
    print("WHISPER SPEECH-TO-TEXT API TEST")
    print("="*60)
    
    # 1. Health check
    print("\n1️⃣ Health Check:")
    try:
        response = requests.get(f"{API_URL}/health")
        if response.status_code == 200:
            print("✅ API ishlayapti!")
            print(f"   {response.json()}")
        else:
            print("❌ API javob bermadi")
            return
    except Exception as e:
        print(f"❌ Xatolik: {e}")
        return
    
    # 2. API ma'lumotlari
    print("\n2️⃣ API Ma'lumotlari:")
    response = requests.get(f"{API_URL}/")
    data = response.json()
    print(f"   Version: {data['version']}")
    print(f"   Model: {data['model']}")
    print(f"   Endpoints: {len(data['endpoints'])} ta")
    
    # 3. Endpointlar
    print("\n3️⃣ Mavjud Endpointlar:")
    for endpoint, description in data['endpoints'].items():
        print(f"   • {endpoint}")
        print(f"     {description}")
    
    print("\n" + "="*60)
    print("MOBIL ILOVA UCHUN QANDAY ISHLATISH:")
    print("="*60)
    
    print("""
    📱 MOBIL ILOVADAN FOYDALANISH:
    
    1. Audio faylni record qiling (mobil ilovada)
    2. API ga POST request yuboring:
       
       URL: http://YOUR_SERVER_IP:8000/transcribe
       Method: POST
       Content-Type: multipart/form-data
       Body: 
         - file: audio fayl (mp3, wav, m4a, flac)
         - language: "uz" (ixtiyoriy)
    
    3. Response qaytadi:
       {
         "success": true,
         "text": "Bu yerda audio matn bo'ladi",
         "language": "uz",
         "filename": "audio.mp3"
       }
    
    📝 DART/FLUTTER MISOL KODI:
    
    ```dart
    import 'package:http/http.dart' as http;
    import 'dart:convert';
    
    Future<String> transcribeAudio(String audioPath) async {
      var request = http.MultipartRequest(
        'POST', 
        Uri.parse('http://YOUR_SERVER_IP:8000/transcribe')
      );
      
      request.files.add(
        await http.MultipartFile.fromPath('file', audioPath)
      );
      
      var response = await request.send();
      var responseData = await response.stream.bytesToString();
      var jsonData = json.decode(responseData);
      
      return jsonData['text'];
    }
    ```
    
    📝 KOTLIN/ANDROID MISOL KODI:
    
    ```kotlin
    fun transcribeAudio(audioFile: File) {
        val client = OkHttpClient()
        val requestBody = MultipartBody.Builder()
            .setType(MultipartBody.FORM)
            .addFormDataPart(
                "file", 
                audioFile.name,
                audioFile.asRequestBody("audio/*".toMediaTypeOrNull())
            )
            .build()
        
        val request = Request.Builder()
            .url("http://YOUR_SERVER_IP:8000/transcribe")
            .post(requestBody)
            .build()
        
        client.newCall(request).execute().use { response ->
            val jsonData = JSONObject(response.body?.string())
            val text = jsonData.getString("text")
            // text ni ishlatish
        }
    }
    ```
    
    📝 SWIFT/iOS MISOL KODI:
    
    ```swift
    func transcribeAudio(audioURL: URL, completion: @escaping (String?) -> Void) {
        let url = URL(string: "http://YOUR_SERVER_IP:8000/transcribe")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        
        let boundary = UUID().uuidString
        request.setValue("multipart/form-data; boundary=\\(boundary)", 
                        forHTTPHeaderField: "Content-Type")
        
        var data = Data()
        data.append("--\\(boundary)\\r\\n".data(using: .utf8)!)
        data.append("Content-Disposition: form-data; name=\"file\"; filename=\"audio.m4a\"\\r\\n".data(using: .utf8)!)
        data.append("Content-Type: audio/m4a\\r\\n\\r\\n".data(using: .utf8)!)
        data.append(try! Data(contentsOf: audioURL))
        data.append("\\r\\n--\\(boundary)--\\r\\n".data(using: .utf8)!)
        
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
    ```
    """)
    
    print("="*60)
    print("MUHIM:")
    print("="*60)
    print("• localhost ni mobil ilovadan ishlatib bo'lmaydi")
    print("• Server IP manzilini ishlating (masalan: 192.168.1.100)")
    print("• Yoki serverni internet orqali deploy qiling")
    print("• Qo'llab-quvvatlanadigan formatlar: mp3, wav, m4a, flac, ogg, webm")
    print("="*60)

if __name__ == "__main__":
    test_api()
