from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen, Request
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import hashlib
import arabic_reshaper
from bidi.algorithm import get_display

PKT = timezone(timedelta(hours=5))
now = datetime.now(PKT)
slot = "morning" if now.hour < 15 else "evening"
date_key = now.strftime("%Y-%m-%d")

# Original couplets for Bazm-e-Sukhan; not attributed to classical poets.
POEMS = [
    ("دریا کی طرح دل میں روانی بھی ضروری ہے\nجینے کے لیے تھوڑی سی حیرانی بھی ضروری ہے", "زندگی کو محسوس کرنا بھی ایک ہنر ہے۔"),
    ("کاغذ پہ اتر آئے تو لفظوں میں چراغاں ہو\nدل بات اگر کہہ دے تو موسم بھی غزل خواں ہو", "دل کی سچی بات اپنا راستہ بنا لیتی ہے۔"),
    ("بارش کی صدا سن کے خیالوں میں چلے ہم\nبھیگی ہوئی گلیوں میں کئی خواب ملے ہم", "کچھ موسم یادوں کے نام ہوتے ہیں۔"),
    ("کتابِ دل کے ورق آج پھر پلٹتے ہیں\nبچھڑ کے لوگ بھی لفظوں میں ساتھ چلتے ہیں", "یادیں کبھی مکمل رخصت نہیں ہوتیں۔"),
    ("چاند کھڑکی پہ ٹھہرا تو خیال آیا\nرات نے کتنے چہروں کو سنبھال رکھا ہے", "تنہائی بھی کبھی خوبصورت ہم سفر ہوتی ہے۔"),
    ("خزاں کے بعد شجر پھر سے مسکراتے ہیں\nجو ٹوٹ جاتے ہیں وہ بھی نئے پتے لاتے ہیں", "ہر اختتام میں آغاز چھپا ہوتا ہے۔"),
    ("ہوا نے پھول سے آہستہ یہ کہا ہوگا\nخوشی بانٹنے سے رنگ اور نکھرتا ہے", "خوبصورتی بانٹنے سے بڑھتی ہے۔"),
    ("کسی کے خواب کی تعبیر بن کے دیکھ ذرا\nچراغ بن نہیں سکتے تو روشنی تو کر", "کسی کے لیے آسانی بن جانا بھی محبت ہے۔"),
    ("پرندے لوٹ کے آتے ہیں شام ڈھلتے ہی\nگھروں کی سمت ہر اک راستہ صدا دیتا ہے", "اپنائیت کا احساس سب سے قیمتی ہے۔"),
    ("لفظوں کے شہر میں لہجے سنبھال کر رکھنا\nکسی کے دل پہ کوئی حرف بار نہ گزرے", "نرم گفتگو دلوں کو قریب کرتی ہے۔"),
    ("پہاڑ چپ ہیں مگر راستے بلاتے ہیں\nقدم بڑھاؤ تو منظر نئے دکھاتے ہیں", "نئے راستے نئے امکان کھولتے ہیں۔"),
    ("چراغ رکھ کے دریچے میں سو گیا کوئی\nہوا بھی آئی تو پہلے اجازت مانگتی رہی", "محبت میں خیال رکھنا بھی عبادت سا ہے۔"),
    ("سمندر آنکھ میں رکھ کر بھی مسکرانا ہے\nیہی ہنر تو زمانے کو کم سکھانا ہے", "حوصلہ خاموشی سے بھی جھلکتا ہے۔"),
    ("شام رنگوں کو سمیٹے تو غزل بنتی ہے\nدل کسی یاد کو چھیڑے تو غزل بنتی ہے", "ہر خوبصورت لمحہ ایک شعر بن سکتا ہے۔"),
    ("جو راستوں میں درختوں کا سایہ بانٹتے ہیں\nوہ دھوپ میں بھی دعاؤں کے پھول پاتے ہیں", "نیکی کا اثر دیر تک رہتا ہے۔"),
    ("کسی دریچے سے آتی ہوئی ہوا کی طرح\nکبھی تو آؤ مرے شہر میں دعا کی طرح", "کچھ آمدیں موسم بدل دیتی ہیں۔"),
]
index = int(hashlib.sha256(f"{date_key}-{slot}".encode()).hexdigest(), 16) % len(POEMS)
poem, thought = POEMS[index]

out = Path("output")
out.mkdir(exist_ok=True)
font_path = Path("fonts/Jameel Noori Nastaleeq.ttf")
if not font_path.exists():
    raise FileNotFoundError("Jameel Noori Nastaleeq font was not downloaded by the workflow.")

W = H = 1080
# Use a real scenic photograph as the background, selected to evoke the poem.
BACKGROUND_URLS = [
    # A curated mix of dusk, rain, sea, mountains, forest and quiet streets.
    # These are visual inspirations; each post uses one atmospheric photograph.
    "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1500534623283-312aade485b7?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1518837695005-2083093ee35b?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1470770841072-f978cf4d019e?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1501785888041-af3ef285b470?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1472214103451-9374bd1c798e?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1493246507139-91e8fad9978e?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1490750967868-88aa4486c946?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1080&h=1080&fit=crop",
]
# Match clear poem themes to suitable scenes; use the full collection for other poems.
# Indices refer to the POEMS list above.
THEME_BACKGROUNDS = {
    0: [11, 3, 5],       # river / flowing water
    2: [3, 11, 0],       # rain / wet weather mood
    4: [9, 1],           # moon / night
    5: [8, 7, 6],        # autumn / trees / renewal
    6: [8, 2],           # flowers / color
    8: [6, 7, 0],        # birds / home / open landscape
    10: [4, 5],          # mountains / paths
    12: [3, 11, 5],      # sea / water
    13: [1, 9],          # evening / twilight
    14: [6, 7, 8],       # trees / shade
}
theme_choices = THEME_BACKGROUNDS.get(index)
if theme_choices:
    bg_index = theme_choices[int(hashlib.sha256(f"theme-{date_key}-{slot}".encode()).hexdigest(), 16) % len(theme_choices)]
else:
    bg_index = int(hashlib.sha256(f"background-{date_key}-{slot}".encode()).hexdigest(), 16) % len(BACKGROUND_URLS)
bg_url = BACKGROUND_URLS[bg_index]
req = Request(bg_url, headers={"User-Agent": "Mozilla/5.0"})
img = Image.open(BytesIO(urlopen(req, timeout=30).read())).convert("RGB").resize((W, H))
# Cinematic treatment inspired by the reference: muted color, deeper shadows,
# and a soft full-frame dark veil. Keep the photograph unobstructed (no box or borders).
img = ImageEnhance.Color(img).enhance(0.62)
img = ImageEnhance.Contrast(img).enhance(1.10)
img = ImageEnhance.Brightness(img).enhance(0.54)
veil = Image.new("RGBA", (W, H), (5, 7, 13, 72))
img = Image.alpha_composite(img.convert("RGBA"), veil).convert("RGB")
draw = ImageDraw.Draw(img)
gold, white = (245, 211, 145), (255, 250, 240)
title_font = ImageFont.truetype(str(font_path), 46)
poem_font = ImageFont.truetype(str(font_path), 74)
footer_font = ImageFont.truetype(str(font_path), 34)

def centered(text, y, font, fill):
    # Let Pillow/RAQM shape the original Urdu Unicode using Jameel Noori Nastaleeq.
    # Do not pre-convert to Arabic presentation forms: Jameel's Urdu glyph mapping
    # expects the original characters and RAQM handles joining and RTL direction.
    bbox = draw.textbbox((0, 0), text, font=font, anchor="mm", direction="rtl", language="ur")
    if bbox[2] <= bbox[0] or bbox[3] <= bbox[1]:
        raise RuntimeError(f"Jameel font produced no visible glyphs for: {text}")
    draw.text((W // 2, y), text, font=font, fill=fill, anchor="mm", direction="rtl", language="ur", stroke_width=2, stroke_fill=(0, 0, 0, 190))

centered("بزمِ سخن", 112, title_font, gold)
for i, line in enumerate(poem.split("\n")):
    centered(line, 385 + i*135, poem_font, white)
centered(thought, 750, footer_font, gold)
centered("روزانہ اردو شاعری", 925, footer_font, white)

filename = f"{date_key}-{slot}.png"
img.save(out / filename)
caption = (
    f"{poem.replace(chr(10), ' ')}\n\n{thought}\n\n"
    "آپ کو اس شعر کا کون سا مصرع زیادہ پسند آیا؟ اپنی رائے کمنٹ میں لکھیے۔\n\n"
    "#بزم_سخن #اردو_شاعری #اردو_ادب #شاعری #احساسات"
)
(out / f"{date_key}-{slot}.txt").write_text(caption, encoding="utf-8")
(out / "LATEST.txt").write_text(
    f"Generated: {date_key} {slot} (Pakistan time)\nImage: {filename}\n\n{caption}\n",
    encoding="utf-8"
)
print(f"Created output/{filename} and caption.")
