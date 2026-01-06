import whisper
import os

def transcribe_audio(audio_path, model_name="small"):
    """
    Audio faylni matniga o'girish
    
    Args:
        audio_path: Audio fayl yo'li
        model_name: Whisper model nomi (tiny, base, small, medium, large)
    
    Returns:
        Transkripsiya natijasi
    """
    print(f"Whisper {model_name} modeli yuklanmoqda...")
    model = whisper.load_model(model_name)
    
    print(f"Audio fayl transkripsiya qilinmoqda: {audio_path}")
    result = model.transcribe(audio_path)
    
    return result

def main():
    # Audio fayl yo'lini kiriting
    audio_file = "audio.mp3"  # Bu yerga audio fayl nomini yozing
    
    if not os.path.exists(audio_file):
        print(f"Ogohlantirish: '{audio_file}' fayli topilmadi!")
        print("Iltimos audio faylni shu papkaga qo'shing yoki yo'lni o'zgartiring.")
        return
    
    # Whisper small model bilan transkripsiya
    result = transcribe_audio(audio_file, model_name="small")
    
    # Natijalarni chiqarish
    print("\n" + "="*50)
    print("TRANSKRIPSIYA NATIJASI:")
    print("="*50)
    print(result["text"])
    print("\n" + "="*50)
    
    # Natijani faylga saqlash
    with open("transcription.txt", "w", encoding="utf-8") as f:
        f.write(result["text"])
    print("Natija 'transcription.txt' fayliga saqlandi.")
    
    # Qo'shimcha ma'lumotlar
    if "language" in result:
        print(f"Aniqlangan til: {result['language']}")

if __name__ == "__main__":
    main()
