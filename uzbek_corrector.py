import re

class UzbekTextCorrector:
    """O'zbek tilidagi keng tarqalgan xatolarni tuzatish"""
    
    def __init__(self):
        # Keng tarqalgan xatolar va ularning to'g'ri varianti
        self.corrections = {
            # Salomlashuvlar
            r'\bslom\b': 'salom',
            r'\bassalom\b': 'assalom',
            r'\bslm\b': 'salom',
            r'\bxayr\b': 'xayr',
            r'\bxyr\b': 'xayr',
            
            # Umumiy so'zlar
            r'\byxshi\b': 'yaxshi',
            r'\byxsh\b': 'yaxshi',
            r'\byakshi\b': 'yaxshi',
            r'\bqnday\b': 'qanday',
            r'\bqnqa\b': 'qancha',
            r'\bmnda\b': 'menda',
            r'\bsnda\b': 'senda',
            r'\bbrmi\b': 'bormi',
            r'\byoq\b': 'yo\'q',
            r'\byq\b': 'yo\'q',
            
            # Fe'llar
            r'\bqlyabman\b': 'qilyapman',
            r'\bqlayman\b': 'qilayman',
            r'\bktyabman\b': 'ketyapman',
            r'\bbraman\b': 'boraman',
            r'\bklaman\b': 'kelaman',
            
            # Raqamlar
            r'\bbr\b': 'bir',
            r'\bikki\b': 'ikki',
            r'\buch\b': 'uch',
            r'\btort\b': 'to\'rt',
            r'\bbesh\b': 'besh',
            
            # Boshqa
            r'\bbu\b': 'bu',
            r'\bshu\b': 'shu',
            r'\bana\b': 'ana',
        }
        
        # Apostroflarni tuzatish
        self.apostrophe_words = [
            "o'", "g'", "sh'", "yo'q", "to'rt", "bo'ldi", "qo'y",
            "so'z", "ko'r", "o'rta", "bo'lim", "to'g'ri"
        ]
    
    def correct(self, text: str) -> str:
        """Matnni tuzatish"""
        if not text:
            return text
        
        corrected = text.lower()
        
        # Regex orqali tuzatish
        for pattern, replacement in self.corrections.items():
            corrected = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)
        
        # Birinchi harfni katta qilish
        if corrected:
            corrected = corrected[0].upper() + corrected[1:]
        
        # Jumlalar oxirida nuqta
        if corrected and not corrected[-1] in '.!?':
            corrected += '.'
        
        return corrected.strip()
    
    def clean_bengali_chars(self, text: str) -> str:
        """Bengal yoki noto'g'ri harflarni olib tashlash"""
        # Faqat lotin harflari, raqamlar va belgilarni qoldirish
        allowed_chars = set(
            'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
            '0123456789 .,!?\'":-' + "'"
        )
        cleaned = ''.join(c for c in text if c in allowed_chars or ord(c) < 128)
        return cleaned.strip()
