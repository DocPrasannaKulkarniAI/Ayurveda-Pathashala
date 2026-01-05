import streamlit as st
import io
import base64
from datetime import datetime
import random

# QR Code generation
try:
    import qrcode
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title="Ayurveda Pathashala",
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ============== CONSTANTS ==============

GPT_URL = "https://chatgpt.com/g/g-695a368565808191995d4e0e3eabe90e-ayurveda-pathashala-by-prakul"
LINKEDIN_URL = "https://www.linkedin.com/in/drprasannakulkarni/"
WEBSITE_URL = "https://atharvaayurtech.com/"
TAGLINE = "Propagating Ayurveda to Smart Minds"

# Rotating Ayurveda Quotes (without source)
AYURVEDA_QUOTES = [
    "स्वस्थस्य स्वास्थ्य रक्षणं आतुरस्य विकार प्रशमनं च",
    "आहारसम्भवं वस्तु रोगाश्चाहारसम्भवाः",
    "हितभुक् मितभुक् ऋतभुक्",
    "अन्नं ब्रह्म",
    "प्रयोजनं चास्य स्वस्थस्य स्वास्थ्यरक्षणम्"
]

# ============== DATA ==============

# Regional Food Mapping
REGIONAL_FOODS = {
    "South": {
        "states": ["Karnataka", "Tamil Nadu", "Kerala", "Andhra Pradesh", "Telangana", "Puducherry", "Lakshadweep"],
        "foods": ["Ragi/ರಾಗಿ", "Rice/ಅಕ್ಕಿ", "Sambar/ಸಾಂಬಾರ್", "Rasam/ರಸಂ", "Coconut/ತೆಂಗಿನಕಾಯಿ", "Curry leaves/ಕರಿಬೇವು", "Buttermilk/ಮಜ್ಜಿಗೆ", "Moringa/ನುಗ್ಗೆ", "Tamarind/ಹುಣಸೆ"],
        "herbs": ["Tulsi/ತುಳಸಿ", "Curry leaves/ಕರಿಬೇವು", "Brahmi/ಬ್ರಾಹ್ಮಿ", "Ashwagandha/ಅಶ್ವಗಂಧ"]
    },
    "North": {
        "states": ["Uttar Pradesh", "Madhya Pradesh", "Rajasthan", "Delhi", "Punjab", "Haryana", "Himachal Pradesh", "Uttarakhand", "Chandigarh"],
        "foods": ["Roti/रोटी", "Dal/दाल", "Khichdi/खिचड़ी", "Lassi/लस्सी", "Sattu/सत्तू", "Paratha/पराठा", "Raita/रायता", "Chana/चना"],
        "herbs": ["Ajwain/अजवाइन", "Methi/मेथी", "Amla/आंवला", "Tulsi/तुलसी", "Pudina/पुदीना"]
    },
    "West": {
        "states": ["Maharashtra", "Gujarat", "Goa", "Dadra and Nagar Haveli and Daman and Diu"],
        "foods": ["Jowar/ज्वारी", "Bajra/बाजरा", "Poha/पोहा", "Thepla/थेपला", "Dhokla/ढोकला", "Kokum/कोकम", "Jaggery/गुळ"],
        "herbs": ["Kokum/कोकम", "Curry leaves/कढीपत्ता", "Hing/हिंग", "Ginger/आले"]
    },
    "East": {
        "states": ["West Bengal", "Odisha", "Bihar", "Jharkhand", "Andaman and Nicobar Islands"],
        "foods": ["Rice/चावल", "Moong dal/मूंग दाल", "Sattu/सत्तू", "Pakhala/पखाला", "Chura/चूड़ा", "Posto/पोस्तो"],
        "herbs": ["Neem/नीम", "Kalmegh/कालमेघ", "Tulsi/तुलसी", "Ginger/अदरक"]
    },
    "Northeast": {
        "states": ["Assam", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Tripura", "Arunachal Pradesh", "Sikkim"],
        "foods": ["Rice/চাউল", "Bamboo shoots/বাঁহ গাজ", "Black rice/ক'লা চাউল", "Ginger/আদা", "Fermented foods"],
        "herbs": ["Ginger/আদা", "Turmeric/হালধি", "Tulsi/তুলসী", "Neem/নিম"]
    },
    "Himalayan": {
        "states": ["Jammu and Kashmir", "Ladakh"],
        "foods": ["Mandua/मंडुआ", "Rajma/राजमा", "Barley/जौ", "Kahwa/कहवा", "Buckwheat/कुट्टू"],
        "herbs": ["Ashwagandha/अश्वगंधा", "Saffron/केसर", "Ginger/अदरक"]
    }
}

# Language configurations with sample phrases
LANGUAGE_CONFIG = {
    "English": {
        "greeting": "Hello",
        "phrases": ["Great job!", "Keep going!", "Well done!", "Excellent!"],
        "food_style": "English names acceptable",
        "form": "You",
        "instructions": "Use clear, simple English appropriate for the age group."
    },
    "Hindi (हिन्दी)": {
        "greeting": "नमस्ते",
        "phrases": ["बहुत अच्छा!", "शाबाश!", "आगे बढ़ो!", "बहुत बढ़िया!"],
        "food_style": "Use Hindi names: खिचड़ी, दाल-रोटी, छाछ, घी",
        "form": "आप (respectful)",
        "instructions": """Use conversational Hindi (बोलचाल की भाषा), NOT Sanskrit-heavy or textbook Hindi.
Use आप form for respect. Include warm terms like 'बेटा/बेटी' for children.
Write complete sentences. Food names in Devanagari script."""
    },
    "Kannada (ಕನ್ನಡ)": {
        "greeting": "ನಮಸ್ಕಾರ",
        "phrases": ["ತುಂಬಾ ಚೆನ್ನಾಗಿದೆ!", "ಮುಂದುವರಿಸಿ!", "ಶಭಾಷ್!", "ಅದ್ಭುತ!"],
        "food_style": "Use Kannada names: ರಾಗಿ ಮುದ್ದೆ, ಬಿಸಿಬೇಳೆ ಬಾತ್, ಮಜ್ಜಿಗೆ, ತುಪ್ಪ",
        "form": "ನೀವು (respectful)",
        "instructions": """Use ಆಡುಮಾತು (spoken/colloquial Kannada), NOT textbook Kannada.
Use ನೀವು form. Include phrases like 'ಹೇಗಿದ್ದೀರಿ?', 'ತುಂಬಾ ಚೆನ್ನಾಗಿದೆ'.
Write like a warm Karnataka teacher speaking. ALL food names in Kannada script.
Avoid English words when Kannada equivalent exists. Complete sentences always."""
    },
    "Tamil (தமிழ்)": {
        "greeting": "வணக்கம்",
        "phrases": ["நல்லா இருக்கு!", "தொடருங்கள்!", "மிக நன்று!", "அருமை!"],
        "food_style": "Use Tamil names: ராகி கஞ்சி, சாம்பார் சாதம், மோர், நெய்",
        "form": "நீங்கள் (respectful)",
        "instructions": """Use பேச்சு வழக்கு (spoken Tamil), NOT formal written Tamil.
Use நீங்கள் form. Include warm terms like 'கண்ணா', 'செல்லம்' for children.
Write like a Tamil teacher speaking naturally. ALL food names in Tamil script."""
    },
    "Telugu (తెలుగు)": {
        "greeting": "నమస్కారం",
        "phrases": ["చాలా బాగుంది!", "కొనసాగించండి!", "భలే!", "అద్భుతం!"],
        "food_style": "Use Telugu names: పెసరట్టు, సాంబార్, మజ్జిగ, నెయ్యి",
        "form": "మీరు (respectful)",
        "instructions": """Use వాడుక భాష (spoken Telugu), NOT formal Telugu.
Use మీరు form. Include warm terms like 'బాబు', 'అమ్మా' for children.
Write like a Telugu teacher speaking naturally. ALL food names in Telugu script."""
    },
    "Malayalam (മലയാളം)": {
        "greeting": "നമസ്കാരം",
        "phrases": ["വളരെ നല്ലത്!", "തുടരുക!", "കൊള്ളാം!", "അതിശയം!"],
        "food_style": "Use Malayalam names: രാഗി കഞ്ഞി, സാമ്പാർ, മോര്, നെയ്യ്",
        "form": "നിങ്ങൾ (respectful)",
        "instructions": """Use spoken Malayalam, NOT formal written style.
Use നിങ്ങൾ form. Write like a Kerala teacher speaking naturally.
ALL food names in Malayalam script. Complete sentences always."""
    },
    "Marathi (मराठी)": {
        "greeting": "नमस्कार",
        "phrases": ["खूप छान!", "पुढे चला!", "शाबास!", "उत्तम!"],
        "food_style": "Use Marathi names: पोहे, थालीपीठ, वरण-भात, तूप, ताक",
        "form": "तुम्ही (respectful)",
        "instructions": """Use बोलीभाषा (spoken Marathi), NOT formal Marathi.
Use तुम्ही form. Include warm terms like 'बाळा', 'मुला/मुली' for children.
Write like a Marathi teacher speaking. ALL food names in Marathi script."""
    },
    "Gujarati (ગુજરાતી)": {
        "greeting": "નમસ્તે",
        "phrases": ["બહુ સરસ!", "આગળ વધો!", "શાબાશ!", "ઉત્તમ!"],
        "food_style": "Use Gujarati names: ખીચડી, થેપલા, છાશ, ઘી, દાળ-ભાત",
        "form": "તમે (respectful)",
        "instructions": """Use spoken Gujarati, NOT formal written style.
Use તમે form. Include warm terms like 'બેટા' for children.
Write like a Gujarati teacher speaking. ALL food names in Gujarati script."""
    },
    "Bengali (বাংলা)": {
        "greeting": "নমস্কার",
        "phrases": ["খুব ভালো!", "এগিয়ে চলো!", "বাহ!", "চমৎকার!"],
        "food_style": "Use Bengali names: খিচুড়ি, মুগ ডাল, ঘি, দই",
        "form": "আপনি/তুমি (respectful/informal)",
        "instructions": """Use spoken Bengali, NOT formal written style.
Use আপনি form for elders, তুমি for peers. Include warm terms like 'সোনা', 'খোকা/খুকি'.
Write like a Bengali teacher speaking. ALL food names in Bengali script."""
    },
    "Punjabi (ਪੰਜਾਬੀ)": {
        "greeting": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ",
        "phrases": ["ਬਹੁਤ ਵਧੀਆ!", "ਅੱਗੇ ਵਧੋ!", "ਸ਼ਾਬਾਸ਼!", "ਬੱਲੇ!"],
        "food_style": "Use Punjabi names: ਖਿਚੜੀ, ਦਾਲ-ਰੋਟੀ, ਲੱਸੀ, ਘਿਓ",
        "form": "ਤੁਸੀਂ (respectful)",
        "instructions": """Use spoken Punjabi, NOT formal written style.
Use ਤੁਸੀਂ form. Include warm terms like 'ਪੁੱਤਰ', 'ਧੀ' for children.
Write like a Punjabi teacher speaking. ALL food names in Gurmukhi script."""
    },
    "Odia (ଓଡ଼ିଆ)": {
        "greeting": "ନମସ୍କାର",
        "phrases": ["ବହୁତ ଭଲ!", "ଆଗକୁ ବଢ଼!", "ସାବାସ!", "ଅଦ୍ଭୁତ!"],
        "food_style": "Use Odia names: ଖିଚୁଡ଼ି, ଡାଲି, ପଖାଳ, ଘିଅ",
        "form": "ଆପଣ (respectful)",
        "instructions": """Use spoken Odia, NOT formal written style.
Use ଆପଣ form. Write like an Odia teacher speaking.
ALL food names in Odia script. Complete sentences always."""
    },
    "Assamese (অসমীয়া)": {
        "greeting": "নমস্কাৰ",
        "phrases": ["বহুত ভাল!", "আগবাঢ়ক!", "বাঃ!", "অসাধাৰণ!"],
        "food_style": "Use Assamese names: খিচিৰি, দাইল, ঘিউ, দৈ",
        "form": "আপুনি (respectful)",
        "instructions": """Use spoken Assamese, NOT formal written style.
Use আপুনি form. Write like an Assamese teacher speaking.
ALL food names in Assamese script."""
    },
    "Urdu (اردو)": {
        "greeting": "آداب",
        "phrases": ["!بہت اچھا", "!آگے بڑھو", "!شاباش", "!بہت خوب"],
        "food_style": "Use Urdu names: کھچڑی، دال روٹی، لسی، گھی",
        "form": "آپ (respectful)",
        "instructions": """Use spoken Urdu, NOT heavily Persianized formal Urdu.
Use آپ form. Include warm terms like 'بیٹا/بیٹی' for children.
Write like an Urdu teacher speaking. Food names in Urdu script."""
    },
    "Sanskrit (संस्कृतम्)": {
        "greeting": "नमस्ते",
        "phrases": ["साधु!", "अग्रे गच्छ!", "शोभनम्!", "उत्तमम्!"],
        "food_style": "Use Sanskrit names: ओदनम्, यूषः, घृतम्, दधि",
        "form": "भवान्/भवती (respectful)",
        "instructions": """Use simple, understandable Sanskrit suitable for students.
Use भवान् (male) / भवती (female) forms. Keep sentences simple and clear."""
    },
    "Konkani (कोंकणी)": {
        "greeting": "नमस्कार",
        "phrases": ["खूब बरें!", "मुखार वच!", "शाबास!", "उत्तम!"],
        "food_style": "Use Konkani names: खिचडी, दाळ-भात, ताक, तूप",
        "form": "तुमी (respectful)",
        "instructions": """Use spoken Konkani, NOT formal written style.
Use तुमी form. Write like a Konkani teacher speaking.
ALL food names in Konkani/Devanagari script."""
    },
    "Manipuri (মৈতৈলোন্)": {
        "greeting": "খুরুমজরী",
        "phrases": ["য়াম্না ফবা!", "মখা চত্থো!", "শাবাস!", "অসিনা মরু!"],
        "food_style": "Use Manipuri names",
        "form": "Respectful forms",
        "instructions": """Use spoken Manipuri. Write like a Manipuri teacher speaking.
Food names in local script where possible."""
    },
    "Nepali (नेपाली)": {
        "greeting": "नमस्ते",
        "phrases": ["धेरै राम्रो!", "अगाडि बढ!", "शाबास!", "उत्कृष्ट!"],
        "food_style": "Use Nepali names: खिचडी, दाल-भात, घिउ, दही",
        "form": "तपाईं (respectful)",
        "instructions": """Use spoken Nepali, NOT formal written style.
Use तपाईं form. Write like a Nepali teacher speaking.
ALL food names in Devanagari script."""
    },
    "Sindhi (سنڌي)": {
        "greeting": "سلام",
        "phrases": ["!تمام سٺو", "!اڳتي وڌو", "!شاباش", "!وڏيرو"],
        "food_style": "Use Sindhi names",
        "form": "توهان (respectful)",
        "instructions": """Use spoken Sindhi. Write like a Sindhi teacher speaking.
Food names in Sindhi script where possible."""
    },
    "Dogri (डोगरी)": {
        "greeting": "नमस्कार",
        "phrases": ["बड़ा चंगा!", "अग्गें बधो!", "शाबाश!", "बड़िया!"],
        "food_style": "Use Dogri names",
        "form": "तुस (respectful)",
        "instructions": """Use spoken Dogri. Write like a Dogri teacher speaking.
Food names in Devanagari script."""
    },
    "Kashmiri (कॉशुर)": {
        "greeting": "आदाब",
        "phrases": ["बोव छुव!", "अगां गछिव!", "शाबाश!", "वरये!"],
        "food_style": "Use Kashmiri names",
        "form": "तोहय (respectful)",
        "instructions": """Use spoken Kashmiri. Write like a Kashmiri teacher speaking."""
    },
    "Maithili (मैथिली)": {
        "greeting": "प्रणाम",
        "phrases": ["बहुत नीक!", "आगाँ बढ़ू!", "शाबास!", "उत्तम!"],
        "food_style": "Use Maithili names: खिचड़ी, दालि-भात, घी, दही",
        "form": "अहाँ (respectful)",
        "instructions": """Use spoken Maithili. Write like a Maithili teacher speaking.
Food names in Devanagari script."""
    },
    "Santali (ᱥᱟᱱᱛᱟᱲᱤ)": {
        "greeting": "ᱡᱚᱦᱟᱨ",
        "phrases": ["ᱵᱟᱝ ᱵᱩᱡᱷᱟᱹᱣ!", "ᱟᱹᱰᱤ ᱥᱟᱨᱦᱟᱣ!", "ᱥᱟᱵᱟᱥ!"],
        "food_style": "Use Santali names",
        "form": "Respectful forms",
        "instructions": """Use spoken Santali. Write like a Santali teacher speaking."""
    },
    "Bodo (बड़ो)": {
        "greeting": "फैसालि",
        "phrases": ["गोजोन मोजां!", "सिगां थां!", "साबास!"],
        "food_style": "Use Bodo names",
        "form": "Respectful forms",
        "instructions": """Use spoken Bodo. Write like a Bodo teacher speaking."""
    }
}

# All Indian States and Union Territories
INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"
]

# Nitya Sevaniya Dravya - Daily Consumables (8 items to rotate)
NITYA_SEVANIYA = [
    {"name": "Shashtika Shali (Aged Rice)", "sanskrit": "षाष्टिक शाली", "benefit": "Light, easily digestible, nourishing"},
    {"name": "Green Gram (Moong)", "sanskrit": "मुद्ग", "benefit": "Best protein source, easy digestion, balances all doshas"},
    {"name": "Barley (Yava)", "sanskrit": "यव", "benefit": "Cooling, digestive, good for Kapha"},
    {"name": "Amla (Indian Gooseberry)", "sanskrit": "आमलकी", "benefit": "Immunity booster, Vitamin C, Rasayana"},
    {"name": "Milk (properly boiled)", "sanskrit": "दुग्ध", "benefit": "Nourishing, builds Ojas, good for brain"},
    {"name": "Saindhava (Rock Salt)", "sanskrit": "सैंधव लवण", "benefit": "Digestive, mineral-rich, best among salts"},
    {"name": "Honey (unheated)", "sanskrit": "मधु", "benefit": "Medicinal, scraping action, NEVER heat"},
    {"name": "Cow Ghee", "sanskrit": "गोघृत", "benefit": "Brain health, digestion, builds Ojas"}
]

# Adharaniya Vega - Natural Urges (age-appropriate)
ADHARANIYA_VEGA = {
    "all_ages": [
        {"vega": "Mutra", "english": "Urination", "message": "Never hold urine — can cause bladder problems"},
        {"vega": "Purisha", "english": "Defecation", "message": "Never suppress bowel urge — causes constipation, toxins"},
        {"vega": "Kshvathu", "english": "Sneezing", "message": "Never suppress sneezing — can cause headache, neck pain"},
        {"vega": "Jrimbha", "english": "Yawning", "message": "Never suppress yawning — body needs oxygen"},
        {"vega": "Kshudha", "english": "Hunger", "message": "Eat when hungry — skipping weakens digestion"},
        {"vega": "Trishna", "english": "Thirst", "message": "Drink when thirsty — dehydration harms all functions"},
        {"vega": "Nidra", "english": "Sleep", "message": "Sleep when tired — rest is essential for health"},
        {"vega": "Ashru", "english": "Tears", "message": "Let tears flow — emotional release is healthy"},
        {"vega": "Kasa", "english": "Cough", "message": "Don't suppress cough — body is clearing airways"},
        {"vega": "Chardi", "english": "Vomiting urge", "message": "Don't suppress vomiting — body is expelling toxins"}
    ],
    "class_5_plus": [
        {"vega": "Adhovata", "english": "Flatus", "message": "Never hold gas — causes bloating, discomfort, Vata imbalance"},
        {"vega": "Shrama Shwasa", "english": "Breathlessness after exertion", "message": "Rest when breathless — don't push beyond limit"}
    ]
}

# Viruddha Ahara - Incompatible Foods
VIRUDDHA_AHARA = [
    {"combination": "Honey + Hot water/food", "reason": "Heated honey becomes toxic (Ama)"},
    {"combination": "Banana + Milk/Curd", "reason": "Heavy, causes congestion, skin issues"},
    {"combination": "Milk + Fish", "reason": "Causes skin diseases, blocks channels"},
    {"combination": "Milk + Sour fruits", "reason": "Curdles milk, causes digestive issues"},
    {"combination": "Ghee + Honey (equal quantities)", "reason": "Toxic combination in equal amounts"},
    {"combination": "Cold water after meals", "reason": "Weakens digestive fire (Agni)"},
    {"combination": "Fruit + Meals", "reason": "Fruits digest faster, cause fermentation"}
]

# Ahara Vidhi - 8 Factors of Eating
AHARA_VIDHI = [
    {"factor": "Prakruti", "sanskrit": "प्रकृति", "meaning": "Nature of food — heavy/light, dry/oily"},
    {"factor": "Karana", "sanskrit": "करण", "meaning": "Processing/cooking method"},
    {"factor": "Samyoga", "sanskrit": "संयोग", "meaning": "Combination of foods"},
    {"factor": "Rashi", "sanskrit": "राशि", "meaning": "Quantity — according to your Agni"},
    {"factor": "Desha", "sanskrit": "देश", "meaning": "Place/region — eat local foods"},
    {"factor": "Kala", "sanskrit": "काल", "meaning": "Time — proper meal timings"},
    {"factor": "Upayoga Samstha", "sanskrit": "उपयोगसंस्थ", "meaning": "Rules for eating"},
    {"factor": "Upayokta", "sanskrit": "उपयोक्ता", "meaning": "The eater's state of mind"}
]

# Eating Rules
EATING_RULES = [
    "Food should be warm (Ushna) and fresh",
    "Food should be unctuous (Snigdha) — include ghee/oil",
    "Eat in proper quantity according to your Agni",
    "Eat only after previous meal is digested",
    "Include all 6 tastes (Rasas) in meals",
    "Avoid too fast or too slow eating",
    "No talking, laughing, TV while eating",
    "Don't eat when angry, anxious, or disturbed",
    "Sit and eat — never stand or walk while eating",
    "Chew food properly — digestion begins in mouth"
]

# UI Labels with translations
LANGUAGES_UI = {
    "English": {
        "select_role": "Select Your Role",
        "student": "Student",
        "teacher": "Teacher",
        "parent": "Parent",
        "your_name": "Your Name",
        "select_class": "Select Class",
        "classes_handled": "Classes You Handle",
        "child_class": "Child's Class",
        "select_state": "Select State",
        "select_language": "Select Language",
        "dietary_pref": "Dietary Preference",
        "vegetarian": "Vegetarian",
        "eggetarian": "Eggetarian",
        "non_vegetarian": "Non-Vegetarian",
        "generate_btn": "Generate My 30-Day Ayurveda Journey 🌿",
        "copy_instruction": "Copy this prompt and paste it in Ayurveda Pathashala GPT",
        "open_gpt": "Open Ayurveda Pathashala GPT",
        "scan_qr": "Or scan QR code",
        "disclaimer_title": "Disclaimer",
        "from": "From",
        "to": "To",
        "step1": "Step 1: Your Role",
        "step2": "Step 2: Your Details",
        "step3": "Step 3: Generate & Use"
    }
}

# ============== HELPER FUNCTIONS ==============

def get_region_for_state(state):
    """Get the region for a given state"""
    for region, data in REGIONAL_FOODS.items():
        if state in data["states"]:
            return region
    return "North"  # Default

def get_regional_foods(state):
    """Get foods and herbs for a state's region"""
    region = get_region_for_state(state)
    return REGIONAL_FOODS.get(region, REGIONAL_FOODS["North"])

def generate_qr_code(url):
    """Generate QR code for URL"""
    if not QR_AVAILABLE:
        return None
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return base64.b64encode(buffer.getvalue()).decode()

def get_age_group(class_num):
    """Determine age group from class"""
    if isinstance(class_num, str) and "-" in class_num:
        # For teachers with range
        return "mixed"
    class_num = int(class_num)
    if class_num <= 4:
        return "young"  # Class 1-4
    elif class_num <= 8:
        return "middle"  # Class 5-8
    else:
        return "senior"  # Class 9-12

def get_nitya_sevaniya_for_prompt():
    """Get formatted Nitya Sevaniya list for prompt"""
    items = []
    for item in NITYA_SEVANIYA:
        items.append(f"• {item['name']} ({item['sanskrit']}) — {item['benefit']}")
    return "\n".join(items)

def get_viruddha_ahara_for_prompt():
    """Get formatted Viruddha Ahara list for prompt"""
    items = []
    for item in VIRUDDHA_AHARA:
        items.append(f"❌ {item['combination']} — {item['reason']}")
    return "\n".join(items)

def get_vega_for_age(age_group):
    """Get age-appropriate Vegas"""
    vegas = ADHARANIYA_VEGA["all_ages"].copy()
    if age_group in ["middle", "senior", "mixed"]:
        vegas.extend(ADHARANIYA_VEGA["class_5_plus"])
    return vegas

def get_eating_rules_for_prompt():
    """Get formatted eating rules"""
    return "\n".join([f"• {rule}" for rule in EATING_RULES])

def get_language_instructions(language, state):
    """Get comprehensive language instructions"""
    lang_config = LANGUAGE_CONFIG.get(language, LANGUAGE_CONFIG["English"])
    regional_foods = get_regional_foods(state)
    
    instructions = f"""
═══════════════════════════════════════
LANGUAGE REQUIREMENTS — CRITICAL
═══════════════════════════════════════

Generate ALL content in {language} following these rules:

1. STYLE: {lang_config['instructions']}

2. GREETING: Start with "{lang_config['greeting']}"

3. WARM PHRASES TO USE: {', '.join(lang_config['phrases'])}

4. RESPECTFUL FORM: Use {lang_config['form']} form throughout

5. FOOD NAMES: {lang_config['food_style']}
   Regional foods for {state}: {', '.join(regional_foods['foods'][:5])}

6. CRITICAL RULES:
   • Write COMPLETE sentences — never truncate
   • Think and write natively in {language} — NOT translated English
   • Use colloquial/spoken style, not textbook formal
   • Include local idioms and cultural references
   • Make it feel like a warm local teacher speaking
   • Every section must be fully written out

7. FOR YOUNG CHILDREN (Class 1-4):
   Use playful, story-like language with characters:
   • Ayur the leaf 🌿 — teaches daily routines
   • Surya the sun ☀️ — teaches morning practices  
   • Anna Paati (grandmother) 👵 — teaches food wisdom
   • Yogi the monkey 🐒 — teaches exercises
"""
    return instructions

def generate_prompt(role, name, class_info, state, language, dietary=None):
    """Generate the comprehensive prompt for the Custom GPT"""
    
    lang_name = language.split(" (")[0] if " (" in language else language
    regional_foods = get_regional_foods(state)
    
    # Determine age group
    if role == "Student":
        age_group = get_age_group(class_info)
    elif role == "Teacher":
        age_group = "mixed"
    else:  # Parent
        age_group = get_age_group(class_info)
    
    # Get age-appropriate Vegas
    vegas = get_vega_for_age(age_group)
    vegas_text = "\n".join([f"• {v['vega']} ({v['english']}): {v['message']}" for v in vegas])
    
    # Build the prompt
    prompt = f"""[AYURVEDA PATHASHALA PROMPT]

═══════════════════════════════════════
BASIC INFORMATION
═══════════════════════════════════════
Role: {role}
Name: {name}
"""
    
    if role == "Student":
        prompt += f"Class: {class_info}\n"
        prompt += f"Age Group: {'Young Learner (Story Mode)' if age_group == 'young' else 'Explorer Mode' if age_group == 'middle' else 'Achiever Mode (Exam Focus)'}\n"
    elif role == "Teacher":
        prompt += f"Classes Handled: {class_info}\n"
    else:  # Parent
        prompt += f"Child's Class: {class_info}\n"
        prompt += f"Dietary Preference: {dietary}\n"
    
    prompt += f"""State: {state}
Region: {get_region_for_state(state)}
Language: {lang_name}

═══════════════════════════════════════
AYURVEDA CONCEPTS TO INCLUDE
═══════════════════════════════════════

📌 NITYA SEVANIYA DRAVYA (Daily Consumables):
Rotate 1-2 items per day across 30 days with benefits:
{get_nitya_sevaniya_for_prompt()}

📌 AHARA VIDHI (8 Factors of Dietetics):
Integrate into Ahara Tip section throughout 30 days:
"""
    
    for item in AHARA_VIDHI:
        prompt += f"• {item['factor']} ({item['sanskrit']}): {item['meaning']}\n"
    
    prompt += f"""
📌 VIRUDDHA AHARA (Incompatible Foods) — MUST TEACH:
{get_viruddha_ahara_for_prompt()}

📌 EATING RULES (Upayoga Samstha):
{get_eating_rules_for_prompt()}

📌 ADHARANIYA VEGA (Natural Urges — NEVER suppress):
Spread across 30 days with health consequences:
{vegas_text}
"""
    
    # Age-specific instructions
    if age_group == "young":
        prompt += """
📌 SPECIAL INSTRUCTIONS FOR CLASS 1-4 (Story Mode):
• Use characters: Ayur 🌿, Surya ☀️, Anna Paati 👵, Yogi 🐒
• Each character teaches their specialty
• Use emojis, simple language, fun activities
• Include coloring suggestions, parent involvement
• Make Vegas fun: "Ayur says: Never hold your pee! Your body is smart!"
• Generate DALL-E cartoon images for each day
"""
    elif age_group == "middle":
        prompt += """
📌 SPECIAL INSTRUCTIONS FOR CLASS 5-8 (Explorer Mode):
• Use scientific explanations appropriate for age
• Include challenges and peer activities
• Explain WHY behind each practice
• Make it engaging with experiments and observations
"""
    else:  # senior or mixed
        prompt += """
📌 SPECIAL INSTRUCTIONS FOR CLASS 9-12 (Achiever Mode):
• Focus on exam stress management
• Include study schedule based on Ayurvedic body clock:
  - 4-6 AM: Memorization (Vata time)
  - 10 AM-2 PM: Problem-solving (Pitta time)
  - 2-6 PM: Creative subjects (Vata time)
• Brain foods: Brahmi, Shankhpushpi, almonds, walnuts
• Pranayama: Anulom-Vilom, Bhramari, Box breathing
• Time management and concentration techniques
"""
    
    # Role-specific additions
    if role == "Parent":
        prompt += f"""
📌 SPECIAL INSTRUCTIONS FOR PARENTS:
• Primary focus: Teaching children Ayurveda at kitchen level
• Include family activities and meal planning
• Dietary adaptation for: {dietary}
• Viruddha Ahara awareness is CRITICAL — teach combinations to avoid
• Include age-appropriate ways to teach child about natural urges
• Family wellness routines for weekends
"""
    elif role == "Teacher":
        prompt += """
📌 SPECIAL INSTRUCTIONS FOR TEACHERS:
• Include classroom activity ideas:
  - Assembly talks on Ayurveda topics
  - Herb identification games
  - Yoga sessions for students
  - Storytelling sessions
  - Quiz competitions
• Personal wellness + teaching resources
• Age-appropriate content for classes handled
"""
    
    # Regional foods
    prompt += f"""
📌 REGIONAL FOODS FOR {state.upper()}:
Use these local foods in recommendations:
Foods: {', '.join(regional_foods['foods'])}
Herbs: {', '.join(regional_foods['herbs'])}
"""
    
    # Language instructions
    prompt += get_language_instructions(language, state)
    
    prompt += """
═══════════════════════════════════════

Please generate Week 1 of my personalized 30-day Ayurveda adoption roadmap.
Follow the daily format with all sections, and ask for "Next" to continue to subsequent weeks.
"""
    
    return prompt

# ============== STYLING ==============

def get_css(dark_mode):
    if dark_mode:
        return """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Nunito:wght@300;400;500;600;700&display=swap');
            
            :root {
                --bg-primary: #1a1a2e;
                --bg-secondary: #16213e;
                --bg-card: #1f2937;
                --bg-card-hover: #2d3748;
                --text-primary: #e8e8e8;
                --text-secondary: #b0b0b0;
                --accent-primary: #4ade80;
                --accent-secondary: #fbbf24;
                --accent-tertiary: #22c55e;
                --border-color: #374151;
                --shadow-color: rgba(0, 0, 0, 0.4);
                --success-bg: #064e3b;
                --success-border: #10b981;
            }
            
            .stApp {
                background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
            }
            
            /* Card Styling */
            .custom-card {
                background: var(--bg-card);
                border-radius: 16px;
                padding: 1.5rem;
                margin-bottom: 1rem;
                border: 1px solid var(--border-color);
                box-shadow: 0 4px 15px var(--shadow-color);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }
            
            .custom-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 25px var(--shadow-color);
            }
            
            /* Headers */
            .main-header {
                font-family: 'Cormorant Garamond', serif;
                font-size: 2.8rem;
                font-weight: 700;
                color: var(--accent-primary);
                text-align: center;
                margin-bottom: 0.3rem;
                text-shadow: 0 0 30px rgba(74, 222, 128, 0.3);
            }
            
            .sub-header {
                font-family: 'Nunito', sans-serif;
                font-size: 1rem;
                color: var(--accent-secondary);
                text-align: center;
                margin-bottom: 0.3rem;
                font-style: italic;
            }
            
            .institution {
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                color: var(--text-secondary);
                text-align: center;
                margin-bottom: 1rem;
            }
            
            .section-title {
                font-family: 'Cormorant Garamond', serif;
                font-size: 1.4rem;
                color: var(--accent-primary);
                margin-bottom: 1rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
            }
            
            /* Progress Steps */
            .progress-container {
                display: flex;
                justify-content: center;
                align-items: center;
                gap: 0.5rem;
                margin: 1.5rem 0;
                flex-wrap: wrap;
            }
            
            .progress-step {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                padding: 0.5rem 1rem;
                border-radius: 20px;
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                transition: all 0.3s ease;
            }
            
            .progress-step.active {
                background: var(--accent-primary);
                color: #1a1a2e;
                font-weight: 600;
            }
            
            .progress-step.inactive {
                background: var(--bg-card);
                color: var(--text-secondary);
                border: 1px solid var(--border-color);
            }
            
            .progress-arrow {
                color: var(--text-secondary);
                font-size: 1.2rem;
            }
            
            /* Prompt Box */
            .prompt-box {
                background: linear-gradient(145deg, #064e3b 0%, #065f46 100%);
                border-radius: 12px;
                padding: 1.5rem;
                color: #ecfdf5;
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                line-height: 1.6;
                border: 1px solid #10b981;
                max-height: 400px;
                overflow-y: auto;
            }
            
            /* QR Section */
            .qr-section {
                display: flex;
                justify-content: center;
                align-items: center;
                gap: 2rem;
                flex-wrap: wrap;
                margin: 1.5rem 0;
                padding: 1.5rem;
                background: var(--bg-card);
                border-radius: 16px;
                border: 2px solid var(--accent-secondary);
            }
            
            .gpt-button {
                display: inline-block;
                background: linear-gradient(145deg, #f59e0b 0%, #d97706 100%);
                color: #1a1a2e !important;
                padding: 1rem 2rem;
                border-radius: 30px;
                font-family: 'Nunito', sans-serif;
                font-weight: 700;
                text-decoration: none;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(245, 158, 11, 0.4);
            }
            
            .gpt-button:hover {
                transform: translateY(-3px);
                box-shadow: 0 8px 25px rgba(245, 158, 11, 0.5);
            }
            
            /* Success Message */
            .success-message {
                background: linear-gradient(145deg, #064e3b 0%, #065f46 100%);
                border: 2px solid #10b981;
                border-radius: 12px;
                padding: 1rem;
                text-align: center;
                color: #ecfdf5;
                font-family: 'Nunito', sans-serif;
                margin: 1rem 0;
                animation: fadeIn 0.5s ease;
            }
            
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(-10px); }
                to { opacity: 1; transform: translateY(0); }
            }
            
            /* Disclaimer */
            .disclaimer-box {
                background: rgba(239, 68, 68, 0.1);
                border-left: 4px solid #ef4444;
                border-radius: 0 12px 12px 0;
                padding: 1rem 1.5rem;
                margin: 1.5rem 0;
            }
            
            .disclaimer-title {
                font-family: 'Nunito', sans-serif;
                font-weight: 700;
                color: #fca5a5;
                margin-bottom: 0.5rem;
            }
            
            .disclaimer-text {
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                color: #fecaca;
                line-height: 1.6;
            }
            
            /* Quote */
            .quote-box {
                text-align: center;
                padding: 1rem;
                margin: 1rem 0;
                font-family: 'Cormorant Garamond', serif;
                font-size: 1.1rem;
                color: var(--accent-secondary);
                font-style: italic;
                border-top: 1px solid var(--border-color);
                border-bottom: 1px solid var(--border-color);
            }
            
            /* Sidebar Styling */
            .sidebar-header {
                font-family: 'Cormorant Garamond', serif;
                font-size: 1.5rem;
                color: var(--accent-primary);
                text-align: center;
                margin-bottom: 1rem;
            }
            
            .sidebar-section {
                background: var(--bg-card);
                border-radius: 12px;
                padding: 1rem;
                margin-bottom: 1rem;
                border: 1px solid var(--border-color);
            }
            
            .sidebar-divider {
                border: none;
                border-top: 1px solid var(--border-color);
                margin: 1rem 0;
            }
            
            .connect-links {
                display: flex;
                justify-content: center;
                gap: 1rem;
                margin: 0.5rem 0;
            }
            
            .connect-link {
                display: inline-flex;
                align-items: center;
                gap: 0.3rem;
                padding: 0.5rem 1rem;
                background: var(--bg-card);
                border-radius: 20px;
                color: var(--accent-primary) !important;
                text-decoration: none;
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                border: 1px solid var(--border-color);
                transition: all 0.3s ease;
            }
            
            .connect-link:hover {
                background: var(--accent-primary);
                color: #1a1a2e !important;
            }
            
            .tagline {
                text-align: center;
                font-family: 'Cormorant Garamond', serif;
                font-size: 0.95rem;
                color: var(--accent-secondary);
                font-style: italic;
                margin: 1rem 0;
            }
            
            .stats-box {
                text-align: center;
                padding: 0.8rem;
                background: linear-gradient(145deg, #064e3b 0%, #065f46 100%);
                border-radius: 10px;
                color: #ecfdf5;
                font-family: 'Nunito', sans-serif;
            }
            
            .stats-number {
                font-size: 1.8rem;
                font-weight: 700;
                color: var(--accent-secondary);
            }
            
            /* Tooltip */
            .tooltip-icon {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 18px;
                height: 18px;
                background: var(--border-color);
                border-radius: 50%;
                font-size: 0.7rem;
                color: var(--text-secondary);
                cursor: help;
                margin-left: 0.3rem;
            }
            
            /* Button Override */
            .stButton > button {
                background: linear-gradient(145deg, #059669 0%, #047857 100%) !important;
                color: white !important;
                font-family: 'Nunito', sans-serif !important;
                font-weight: 600 !important;
                border: none !important;
                border-radius: 30px !important;
                padding: 0.8rem 2rem !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 15px rgba(5, 150, 105, 0.4) !important;
            }
            
            .stButton > button:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 20px rgba(5, 150, 105, 0.5) !important;
            }
            
            /* Hide Streamlit elements */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            
            /* Mobile Optimization */
            @media (max-width: 768px) {
                .main-header { font-size: 2rem; }
                .progress-container { gap: 0.3rem; }
                .progress-step { padding: 0.4rem 0.8rem; font-size: 0.75rem; }
                .qr-section { flex-direction: column; gap: 1rem; }
                .custom-card { padding: 1rem; }
            }
        </style>
        """
    else:
        return """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Nunito:wght@300;400;500;600;700&display=swap');
            
            :root {
                --bg-primary: #f0fdf4;
                --bg-secondary: #ecfdf5;
                --bg-card: #ffffff;
                --bg-card-hover: #f8fafc;
                --text-primary: #1a1a1a;
                --text-secondary: #4b5563;
                --accent-primary: #166534;
                --accent-secondary: #b45309;
                --accent-tertiary: #15803d;
                --border-color: #d1d5db;
                --shadow-color: rgba(0, 0, 0, 0.1);
                --success-bg: #dcfce7;
                --success-border: #22c55e;
            }
            
            .stApp {
                background: linear-gradient(135deg, var(--bg-primary) 0%, #fefce8 50%, var(--bg-secondary) 100%);
            }
            
            /* Card Styling */
            .custom-card {
                background: var(--bg-card);
                border-radius: 16px;
                padding: 1.5rem;
                margin-bottom: 1rem;
                border: 1px solid var(--border-color);
                box-shadow: 0 4px 15px var(--shadow-color);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }
            
            .custom-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 25px var(--shadow-color);
            }
            
            /* Headers */
            .main-header {
                font-family: 'Cormorant Garamond', serif;
                font-size: 2.8rem;
                font-weight: 700;
                color: var(--accent-primary);
                text-align: center;
                margin-bottom: 0.3rem;
                text-shadow: 2px 2px 4px rgba(22, 101, 52, 0.1);
            }
            
            .sub-header {
                font-family: 'Nunito', sans-serif;
                font-size: 1rem;
                color: var(--accent-secondary);
                text-align: center;
                margin-bottom: 0.3rem;
                font-style: italic;
            }
            
            .institution {
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                color: var(--text-secondary);
                text-align: center;
                margin-bottom: 1rem;
            }
            
            .section-title {
                font-family: 'Cormorant Garamond', serif;
                font-size: 1.4rem;
                color: var(--accent-primary);
                margin-bottom: 1rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
            }
            
            /* Progress Steps */
            .progress-container {
                display: flex;
                justify-content: center;
                align-items: center;
                gap: 0.5rem;
                margin: 1.5rem 0;
                flex-wrap: wrap;
            }
            
            .progress-step {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                padding: 0.5rem 1rem;
                border-radius: 20px;
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                transition: all 0.3s ease;
            }
            
            .progress-step.active {
                background: var(--accent-primary);
                color: white;
                font-weight: 600;
            }
            
            .progress-step.inactive {
                background: var(--bg-card);
                color: var(--text-secondary);
                border: 1px solid var(--border-color);
            }
            
            .progress-arrow {
                color: var(--text-secondary);
                font-size: 1.2rem;
            }
            
            /* Prompt Box */
            .prompt-box {
                background: linear-gradient(145deg, #166534 0%, #15803d 100%);
                border-radius: 12px;
                padding: 1.5rem;
                color: #f0fdf4;
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                line-height: 1.6;
                border: 1px solid #22c55e;
                max-height: 400px;
                overflow-y: auto;
            }
            
            /* QR Section */
            .qr-section {
                display: flex;
                justify-content: center;
                align-items: center;
                gap: 2rem;
                flex-wrap: wrap;
                margin: 1.5rem 0;
                padding: 1.5rem;
                background: linear-gradient(145deg, #fef3c7 0%, #fde68a 100%);
                border-radius: 16px;
                border: 2px solid var(--accent-secondary);
            }
            
            .gpt-button {
                display: inline-block;
                background: linear-gradient(145deg, #166534 0%, #15803d 100%);
                color: white !important;
                padding: 1rem 2rem;
                border-radius: 30px;
                font-family: 'Nunito', sans-serif;
                font-weight: 700;
                text-decoration: none;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(22, 101, 52, 0.3);
            }
            
            .gpt-button:hover {
                transform: translateY(-3px);
                box-shadow: 0 8px 25px rgba(22, 101, 52, 0.4);
            }
            
            /* Success Message */
            .success-message {
                background: linear-gradient(145deg, #dcfce7 0%, #bbf7d0 100%);
                border: 2px solid #22c55e;
                border-radius: 12px;
                padding: 1rem;
                text-align: center;
                color: #166534;
                font-family: 'Nunito', sans-serif;
                margin: 1rem 0;
                animation: fadeIn 0.5s ease;
            }
            
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(-10px); }
                to { opacity: 1; transform: translateY(0); }
            }
            
            /* Disclaimer */
            .disclaimer-box {
                background: #fef2f2;
                border-left: 4px solid #dc2626;
                border-radius: 0 12px 12px 0;
                padding: 1rem 1.5rem;
                margin: 1.5rem 0;
            }
            
            .disclaimer-title {
                font-family: 'Nunito', sans-serif;
                font-weight: 700;
                color: #dc2626;
                margin-bottom: 0.5rem;
            }
            
            .disclaimer-text {
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                color: #7f1d1d;
                line-height: 1.6;
            }
            
            /* Quote */
            .quote-box {
                text-align: center;
                padding: 1rem;
                margin: 1rem 0;
                font-family: 'Cormorant Garamond', serif;
                font-size: 1.1rem;
                color: var(--accent-secondary);
                font-style: italic;
                border-top: 1px solid var(--border-color);
                border-bottom: 1px solid var(--border-color);
            }
            
            /* Sidebar Styling */
            .sidebar-header {
                font-family: 'Cormorant Garamond', serif;
                font-size: 1.5rem;
                color: var(--accent-primary);
                text-align: center;
                margin-bottom: 1rem;
            }
            
            .sidebar-section {
                background: var(--bg-card);
                border-radius: 12px;
                padding: 1rem;
                margin-bottom: 1rem;
                border: 1px solid var(--border-color);
            }
            
            .sidebar-divider {
                border: none;
                border-top: 1px solid var(--border-color);
                margin: 1rem 0;
            }
            
            .connect-links {
                display: flex;
                justify-content: center;
                gap: 1rem;
                margin: 0.5rem 0;
            }
            
            .connect-link {
                display: inline-flex;
                align-items: center;
                gap: 0.3rem;
                padding: 0.5rem 1rem;
                background: var(--bg-card);
                border-radius: 20px;
                color: var(--accent-primary) !important;
                text-decoration: none;
                font-family: 'Nunito', sans-serif;
                font-size: 0.85rem;
                border: 1px solid var(--border-color);
                transition: all 0.3s ease;
            }
            
            .connect-link:hover {
                background: var(--accent-primary);
                color: white !important;
            }
            
            .tagline {
                text-align: center;
                font-family: 'Cormorant Garamond', serif;
                font-size: 0.95rem;
                color: var(--accent-secondary);
                font-style: italic;
                margin: 1rem 0;
            }
            
            .stats-box {
                text-align: center;
                padding: 0.8rem;
                background: linear-gradient(145deg, #dcfce7 0%, #bbf7d0 100%);
                border-radius: 10px;
                color: #166534;
                font-family: 'Nunito', sans-serif;
            }
            
            .stats-number {
                font-size: 1.8rem;
                font-weight: 700;
                color: var(--accent-secondary);
            }
            
            /* Tooltip */
            .tooltip-icon {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 18px;
                height: 18px;
                background: var(--border-color);
                border-radius: 50%;
                font-size: 0.7rem;
                color: var(--text-secondary);
                cursor: help;
                margin-left: 0.3rem;
            }
            
            /* Button Override */
            .stButton > button {
                background: linear-gradient(145deg, #166534 0%, #15803d 100%) !important;
                color: white !important;
                font-family: 'Nunito', sans-serif !important;
                font-weight: 600 !important;
                border: none !important;
                border-radius: 30px !important;
                padding: 0.8rem 2rem !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 15px rgba(22, 101, 52, 0.3) !important;
            }
            
            .stButton > button:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 20px rgba(22, 101, 52, 0.4) !important;
            }
            
            /* Hide Streamlit elements */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            
            /* Mobile Optimization */
            @media (max-width: 768px) {
                .main-header { font-size: 2rem; }
                .progress-container { gap: 0.3rem; }
                .progress-step { padding: 0.4rem 0.8rem; font-size: 0.75rem; }
                .qr-section { flex-direction: column; gap: 1rem; }
                .custom-card { padding: 1rem; }
            }
        </style>
        """

# ============== MAIN APP ==============

def main():
    # Initialize session state
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    if "generated_prompt" not in st.session_state:
        st.session_state.generated_prompt = None
    if "show_prompt" not in st.session_state:
        st.session_state.show_prompt = False
    if "prompts_generated" not in st.session_state:
        st.session_state.prompts_generated = 0
    if "current_step" not in st.session_state:
        st.session_state.current_step = 1
    
    # Apply CSS
    st.markdown(get_css(st.session_state.dark_mode), unsafe_allow_html=True)
    
    # ============== SIDEBAR ==============
    with st.sidebar:
        st.markdown('<p class="sidebar-header">🌿 Ayurveda Pathashala</p>', unsafe_allow_html=True)
        
        # Settings Section
        st.markdown("### ⚙️ Settings")
        dark_mode = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
        if dark_mode != st.session_state.dark_mode:
            st.session_state.dark_mode = dark_mode
            st.rerun()
        
        st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
        
        # Session Stats
        st.markdown("### 📊 Session Stats")
        st.markdown(f"""
        <div class="stats-box">
            <div class="stats-number">{st.session_state.prompts_generated}</div>
            <div>Prompts Generated</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
        
        # About Section
        with st.expander("📖 About This App"):
            st.markdown("""
            **Ayurveda Pathashala** generates personalized 30-day Ayurveda lifestyle roadmaps for:
            
            🎓 **Students** (Class 1-12)
            - Age-appropriate content
            - Exam stress management
            - Study optimization
            
            👨‍🏫 **Teachers**
            - Classroom activities
            - Personal wellness
            
            👪 **Parents**
            - Kitchen-level Ayurveda
            - Family wellness
            - Child health education
            
            ---
            
            **How to Use:**
            1. Select your role
            2. Fill in your details
            3. Generate prompt
            4. Copy & paste in GPT
            5. Get your 30-day roadmap!
            
            ---
            
            **Ayurveda Concepts Covered:**
            - Dinacharya (Daily Routines)
            - Ahara Vidhi (Dietetics)
            - Nitya Sevaniya (Daily Consumables)
            - Viruddha Ahara (Incompatible Foods)
            - Adharaniya Vega (Natural Urges)
            - Sadvrtta (Code of Conduct)
            """)
        
        st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
        
        # Creator Section
        st.markdown("### 👨‍⚕️ Created By")
        st.markdown("""
        <div style="text-align: center; font-family: 'Nunito', sans-serif; font-size: 0.9rem;">
            <strong>Prof.(Dr.) Prasanna Kulkarni</strong><br>
            <span style="font-size: 0.8rem; opacity: 0.8;">Sri Kalabyraveshwara Swamy<br>Ayurvedic Medical College<br>Bangalore</span>
        </div>
        """, unsafe_allow_html=True)
        
        # Connect Links
        st.markdown("### 🔗 Connect")
        st.markdown(f"""
        <div class="connect-links">
            <a href="{LINKEDIN_URL}" target="_blank" class="connect-link">💼 LinkedIn</a>
            <a href="{WEBSITE_URL}" target="_blank" class="connect-link">🌐 Website</a>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
        
        # Tagline
        st.markdown(f'<p class="tagline">"{TAGLINE}"</p>', unsafe_allow_html=True)
        
        # Feedback
        st.markdown("### 📧 Feedback")
        st.markdown("""
        <div style="text-align: center;">
            <a href="https://forms.gle/your-form-link" target="_blank" style="
                display: inline-block;
                padding: 0.5rem 1.5rem;
                background: linear-gradient(145deg, #f59e0b, #d97706);
                color: #1a1a2e;
                border-radius: 20px;
                text-decoration: none;
                font-family: 'Nunito', sans-serif;
                font-weight: 600;
                font-size: 0.85rem;
            ">Give Feedback</a>
        </div>
        """, unsafe_allow_html=True)
    
    # ============== MAIN CONTENT ==============
    
    # Header
    st.markdown('<p class="main-header">🌿 Ayurveda Pathashala 🌿</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">An AI initiative by Prof.(Dr.) Prasanna Kulkarni</p>', unsafe_allow_html=True)
    st.markdown('<p class="institution">Sri Kalabyraveshwara Swamy Ayurvedic Medical College, Bangalore</p>', unsafe_allow_html=True)
    
    # Progress Indicator
    step1_class = "active" if st.session_state.current_step >= 1 else "inactive"
    step2_class = "active" if st.session_state.current_step >= 2 else "inactive"
    step3_class = "active" if st.session_state.current_step >= 3 else "inactive"
    
    st.markdown(f"""
    <div class="progress-container">
        <div class="progress-step {step1_class}">1️⃣ Your Role</div>
        <span class="progress-arrow">→</span>
        <div class="progress-step {step2_class}">2️⃣ Your Details</div>
        <span class="progress-arrow">→</span>
        <div class="progress-step {step3_class}">3️⃣ Generate & Use</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Step 1: Role Selection
    st.markdown("""
    <div class="custom-card">
        <p class="section-title">🎭 Step 1: Select Your Role</p>
    </div>
    """, unsafe_allow_html=True)
    
    role = st.radio(
        "Who are you?",
        options=["Student", "Teacher", "Parent"],
        horizontal=True,
        label_visibility="collapsed"
    )
    
    if role:
        st.session_state.current_step = 2
    
    # Step 2: Details
    st.markdown("""
    <div class="custom-card">
        <p class="section-title">📝 Step 2: Your Details</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("👤 Your Name", placeholder="Enter your name")
        
        state = st.selectbox(
            "📍 Select State",
            options=INDIAN_STATES,
            index=10,  # Karnataka
            help="This helps us suggest regional foods and herbs"
        )
    
    with col2:
        # Class selection based on role
        if role == "Student":
            class_info = st.selectbox(
                "📚 Select Class",
                options=list(range(1, 13)),
                help="Content will be customized for your age group"
            )
        elif role == "Teacher":
            st.markdown("**📚 Classes You Handle**")
            col_from, col_to = st.columns(2)
            with col_from:
                class_from = st.selectbox("From", options=list(range(1, 13)), index=0)
            with col_to:
                class_to = st.selectbox("To", options=list(range(1, 13)), index=4)
            class_info = f"Class {class_from} to Class {class_to}"
        else:  # Parent
            class_info = st.selectbox(
                "👶 Child's Class",
                options=list(range(1, 13)),
                help="Content will be age-appropriate for your child"
            )
        
        # Language selection
        language = st.selectbox(
            "🌐 Select Language",
            options=list(LANGUAGE_CONFIG.keys()),
            help="The GPT will generate content in this language"
        )
    
    # Dietary preference for parents
    dietary = None
    if role == "Parent":
        st.markdown("**🍽️ Dietary Preference**")
        dietary = st.radio(
            "Select dietary preference",
            options=["Vegetarian", "Eggetarian", "Non-Vegetarian"],
            horizontal=True,
            label_visibility="collapsed",
            help="Food recommendations will be based on this"
        )
    
    # Step 3: Generate
    st.markdown("""
    <div class="custom-card">
        <p class="section-title">🚀 Step 3: Generate Your Roadmap</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Generate Button
    if st.button("✨ Generate My 30-Day Ayurveda Journey 🌿", use_container_width=True):
        if not name.strip():
            st.error("⚠️ Please enter your name")
        else:
            st.session_state.current_step = 3
            prompt = generate_prompt(role, name, class_info, state, language, dietary)
            st.session_state.generated_prompt = prompt
            st.session_state.show_prompt = True
            st.session_state.prompts_generated += 1
            st.rerun()
    
    # Display Generated Prompt
    if st.session_state.show_prompt and st.session_state.generated_prompt:
        # Success Message
        st.markdown("""
        <div class="success-message">
            ✨ <strong>Success!</strong> Your personalized prompt has been generated!
        </div>
        """, unsafe_allow_html=True)
        
        # Prompt Display
        st.markdown("### 📋 Your Generated Prompt")
        st.code(st.session_state.generated_prompt, language=None)
        
        # QR Code and Button Section
        qr_base64 = generate_qr_code(GPT_URL)
        
        if qr_base64:
            st.markdown(f"""
            <div class="qr-section">
                <div style="text-align: center;">
                    <a href="{GPT_URL}" target="_blank" class="gpt-button">
                        🚀 Open Ayurveda Pathashala GPT
                    </a>
                    <p style="margin-top: 0.5rem; font-size: 0.85rem; color: #666;">Click to open in new tab</p>
                </div>
                <div style="text-align: center;">
                    <img src="data:image/png;base64,{qr_base64}" alt="QR Code" style="border-radius: 10px; box-shadow: 0 4px 10px rgba(0,0,0,0.1);">
                    <p style="margin-top: 0.5rem; font-size: 0.85rem; color: #666;">Or scan QR code</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="qr-section">
                <a href="{GPT_URL}" target="_blank" class="gpt-button">
                    🚀 Open Ayurveda Pathashala GPT
                </a>
            </div>
            """, unsafe_allow_html=True)
        
        # Instructions
        with st.expander("📖 How to Use This Prompt"):
            st.markdown("""
            1. **Copy the prompt** using the copy icon on the code block above
            2. **Click the button** or scan QR to open Ayurveda Pathashala GPT
            3. **Paste the prompt** in the chat and send
            4. **Receive Week 1** of your personalized 30-day roadmap
            5. **Type "Next"** after completing each week to get the next week
            
            ---
            
            **Tips for Best Results:**
            - Complete each week before moving to next
            - Follow the daily practices consistently
            - Adapt suggestions to your lifestyle
            - Involve family for better adherence
            """)
    
    # Disclaimer
    st.markdown("""
    <div class="disclaimer-box">
        <p class="disclaimer-title">⚠️ Disclaimer</p>
        <p class="disclaimer-text">
        Ayurveda Pathashala is designed for <strong>educational purposes only</strong>. This app assumes users are in good health 
        and provides general Ayurvedic lifestyle guidance — not clinical, diagnostic, or therapeutic advice. 
        For any health concerns, please consult a qualified Ayurvedic practitioner or healthcare professional.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Rotating Quote
    quote = random.choice(AYURVEDA_QUOTES)
    st.markdown(f"""
    <div class="quote-box">
        🌿 "{quote}" 🌿
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()