import whisper
import torch

def advanced_transcription(audio_path):
    """
    Qo'shimcha sozlamalar bilan transkripsiya
    """
    # GPU mavjudligini tekshirish
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Qurilma: {device}")
    
    # Modelni yuklash
    model = whisper.load_model("small", device=device)
    
    # Qo'shimcha parametrlar bilan transkripsiya
    result = model.transcribe(
        audio_path,
        language="uz",  # Tilni belgilash (uz, ru, en va h.k.)
        task="transcribe",  # yoki "translate" - ingliz tiliga tarjima qilish uchun
        fp16=False,  # GPU uchun tezlashtirish
        verbose=True,  # Batafsil chiqarish
    )
    
    return result

def transcribe_with_timestamps(audio_path):
    """
    Vaqt belgilari bilan transkripsiya
    """
    model = whisper.load_model("small")
    result = model.transcribe(audio_path)
    
    print("\nSegmentlar vaqt belgilari bilan:")
    print("="*60)
    
    for segment in result["segments"]:
        start = segment["start"]
        end = segment["end"]
        text = segment["text"]
        print(f"[{start:.2f}s - {end:.2f}s]: {text}")
    
    return result

if __name__ == "__main__":
    audio_file = "audio.mp3"
    
    print("1. Oddiy transkripsiya")
    print("2. Qo'shimcha sozlamalar bilan")
    print("3. Vaqt belgilari bilan")
    
    choice = input("\nTanlang (1-3): ")
    
    if choice == "1":
        model = whisper.load_model("small")
        result = model.transcribe(audio_file)
        print(result["text"])
    elif choice == "2":
        result = advanced_transcription(audio_file)
        print(result["text"])
    elif choice == "3":
        result = transcribe_with_timestamps(audio_file)
