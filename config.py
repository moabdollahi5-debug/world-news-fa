import os

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

# Persian-language feeds from Iranian news organizations and news outlets.
# Trust values are editorial weights, not endorsements.
SOURCES = {
    "ایرنا": ("https://www.irna.ir/rss/tp/1018", 5),
    "ایرنا - اقتصاد": ("https://www.irna.ir/rss/tp/20", 5),
    "ایسنا": ("https://www.isna.ir/rss", 5),
    "مهر": ("https://www.mehrnews.com/rss", 5),
    "تسنیم": ("https://www.tasnimnews.com/fa/rss", 4),
    "باشگاه خبرنگاران جوان": ("https://www.yjc.ir/fa/rss/allnews", 4),
    "تابناک": ("https://www.tabnak.ir/fa/rss/allnews", 4),
    "خبرآنلاین": ("https://www.khabaronline.ir/rss", 4),
    "عصر ایران": ("https://www.asriran.com/fa/rss/allnews", 4),
    "انتخاب": ("https://www.entekhab.ir/fa/rss/allnews", 4),
}

MAX_POSTS_PER_RUN = 3
MIN_SCORE_TO_PUBLISH = 66
MAX_AGE_HOURS = 24
STATE_FILE = "state.json"
REQUEST_TIMEOUT = 25
MAX_ITEMS_PER_FEED = 50

# A broad relevance filter to reduce international stories in general-purpose feeds.
IRAN_RELEVANCE_TERMS = [
    "ایران", "ایرانی", "تهران", "دولت", "مجلس", "رئیس جمهور", "رئیس‌جمهور",
    "وزیر", "وزارت", "استاندار", "استانداری", "فرماندار", "شهرداری",
    "سپاه", "ارتش", "نیروی انتظامی", "فراجا", "قوه قضاییه", "دادگستری",
    "بانک مرکزی", "بورس تهران", "یارانه", "بنزین", "گازوئیل", "تومان", "ریال",
    "خودرو", "مسکن", "معیشت", "کالابرگ", "کنکور", "دانشگاه", "مدارس",
    "آموزش و پرورش", "تامین اجتماعی", "تأمین اجتماعی", "هلال احمر", "هواشناسی",
    "آب و برق", "قطعی برق", "ناترازی انرژی", "نفت ایران", "گاز ایران",
    "خوزستان", "اصفهان", "شیراز", "مشهد", "تبریز", "کرمان", "یزد", "قم",
    "رشت", "اهواز", "کرج", "ارومیه", "زاهدان", "بندرعباس", "ساری", "قزوین",
    "اردبیل", "همدان", "سنندج", "ایلام", "بوشهر", "گرگان", "زنجان",
    "چهارمحال", "کهگیلویه", "سیستان", "بلوچستان", "مازندران", "گیلان",
    "کردستان", "لرستان", "گلستان", "هرمزگان", "خراسان", "آذربایجان",
]
