"""
API ni test qilish uchun misollar
"""
import requests

API_URL = "http://localhost:8000"

def test_health():
    """API ishlayotganini tekshirish"""
    response = requests.get(f"{API_URL}/health")
    print("Health Check:", response.json())

def test_transcribe(audio_file_path):
    """Oddiy transkripsiya"""
    with open(audio_file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(f"{API_URL}/transcribe", files=files)
    
    print("\n" + "="*60)
    print("TRANSKRIPSIYA NATIJASI:")
    print("="*60)
    result = response.json()
    print(f"Matn: {result['text']}")
    print(f"Til: {result['language']}")
    print(f"Fayl: {result['filename']}")
    print("="*60)

def test_transcribe_with_timestamps(audio_file_path):
    """Vaqt belgilari bilan transkripsiya"""
    with open(audio_file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(f"{API_URL}/transcribe/with-timestamps", files=files)
    
    print("\n" + "="*60)
    print("VAQT BELGILARI BILAN TRANSKRIPSIYA:")
    print("="*60)
    result = response.json()
    
    for segment in result['segments']:
        print(f"[{segment['start']}s - {segment['end']}s]: {segment['text']}")
    
    print("="*60)

def test_transcribe_with_language(audio_file_path, language="uz"):
    """Tilni belgilab transkripsiya"""
    with open(audio_file_path, "rb") as f:
        files = {"file": f}
        data = {"language": language}
        response = requests.post(f"{API_URL}/transcribe", files=files, data=data)
    
    print(f"\nTil ({language}) bilan transkripsiya:", response.json()['text'])

def test_translate(audio_file_path):
    """Ingliz tiliga tarjima"""
    with open(audio_file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(f"{API_URL}/transcribe/translate", files=files)
    
    print("\n" + "="*60)
    print("TARJIMA (INGLIZ TILIGA):")
    print("="*60)
    result = response.json()
    print(f"Asl til: {result['original_language']}")
    print(f"Tarjima: {result['text']}")
    print("="*60)

if __name__ == "__main__":
    # Audio fayl yo'lini kiriting
    audio_file = "audio.mp3"
    
    print("API testlari:")
    print("1. Health check")
    print("2. Oddiy transkripsiya")
    print("3. Vaqt belgilari bilan")
    print("4. Til belgilab (uz)")
    print("5. Ingliz tiliga tarjima")
    
    choice = input("\nTanlang (1-5): ")
    
    if choice == "1":
        test_health()
    elif choice == "2":
        test_transcribe(audio_file)
    elif choice == "3":
        test_transcribe_with_timestamps(audio_file)
    elif choice == "4":
        test_transcribe_with_language(audio_file, "uz")
    elif choice == "5":
        test_translate(audio_file)
    else:
        print("Noto'g'ri tanlov!")
