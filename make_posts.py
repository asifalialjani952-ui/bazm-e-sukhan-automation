from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen, Request
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import hashlib
import arabic_reshaper
from bidi.algorithm import get_display

PKT = timezone(timedelta(hours=5))
now = datetime.now(PKT)
slot = "morning" if now.hour < 15 else "evening"
date_key = now.strftime("%Y-%m-%d")

# Original couplets for Bazm-e-Sukhan; not attributed to classical poets.
POEMS = [
    ("خاموشیوں میں بھی اک داستان ہوتی ہے\nہر مسکراہٹ کے پیچھے تھکن جوان ہوتی ہے", "کچھ احساس لفظوں کے محتاج نہیں ہوتے۔"),
    ("وقت کے ساتھ سبھی رنگ بدل جاتے ہیں\nکچھ تعلق مگر دل میں اتر جاتے ہیں", "رشتوں کی خوبصورتی خلوص میں ہے۔"),
    ("چراغِ دل کو ہوا سے بچا کے رکھنا تم\nیہ روشنی ہی اندھیروں میں کام آئے گی", "امید کا دامن کبھی ہاتھ سے نہ چھوڑیں۔"),
    ("جو دل کے قریب ہوں وہ دور کب ہوتے ہیں\nیاد کے چراغ کبھی بے نور کب ہوتے ہیں", "محبت فاصلے نہیں دیکھا کرتی۔"),
    ("سفر کٹھن ہو تو حوصلہ سنبھالے رکھنا\nہر ایک رات کے آگے سحر بھی آتی ہے", "ہر مشکل کے بعد آسانی ہے۔"),
    ("لفظ کم ہوں تو احساس بولتے ہیں\nسچے لوگ خاموشی میں بھی ملتے ہیں", "خلوص ہمیشہ پہچانا جاتا ہے۔"),
    ("کبھی خود سے بھی ملاقات کیا کرو\nدل کی سنو، کچھ بات کیا کرو", "اپنے دل کو وقت دینا بھی ضروری ہے۔"),
    ("یہ زندگی ہے، یہاں موسم بدلتے رہتے ہیں\nجو صبر کرتے ہیں، وہ سنبھلتے رہتے ہیں", "حوصلہ رکھیں، وقت بدلتا رہتا ہے۔"),
]
index = int(hashlib.sha256(f"{date_key}-{slot}".encode()).hexdigest(), 16) % len(POEMS)
poem, thought = POEMS[index]

out = Path("output")
out.mkdir(exist_ok=True)
font_path = Path("/tmp/NotoNastaliqUrdu.ttf")
font_url = "https://raw.githubusercontent.com/google/fonts/main/ofl/notonastaliqurdu/NotoNastaliqUrdu%5Bwght%5D.ttf"
if not font_path.exists():
    req = Request(font_url, headers={"User-Agent": "Mozilla/5.0"})
    font_path.write_bytes(urlopen(req, timeout=30).read())

W = H = 1080
# Use a real scenic photograph as the background, selected to evoke the poem.
BACKGROUND_URLS = [
    "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1500534623283-312aade485b7?w=1080&h=1080&fit=crop",
    "https://images.unsplash.com/photo-1518837695005-2083093ee35b?w=1080&h=1080&fit=crop",
]
bg_url = BACKGROUND_URLS[index % len(BACKGROUND_URLS)]
req = Request(bg_url, headers={"User-Agent": "Mozilla/5.0"})
img = Image.open(BytesIO(urlopen(req, timeout=30).read())).convert("RGB").resize((W, H))
# Dark translucent panel keeps the photograph visible while making Urdu readable.
panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
pd.rounded_rectangle((105, 300, 975, 790), radius=42, fill=(12, 15, 27, 165), outline=(230, 190, 120, 225), width=3)
img = Image.alpha_composite(img.convert("RGBA"), panel).convert("RGB")
draw = ImageDraw.Draw(img)
gold, white = (245, 211, 145), (255, 250, 240)
draw.rounded_rectangle((32,32,1048,1048), radius=34, outline=gold, width=4)
title_font = ImageFont.truetype(str(font_path), 46)
poem_font = ImageFont.truetype(str(font_path), 64)
footer_font = ImageFont.truetype(str(font_path), 34)

def centered(text, y, font, fill):
    shaped = get_display(arabic_reshaper.reshape(text))
    box = draw.textbbox((0,0), shaped, font=font)
    draw.text(((W-(box[2]-box[0]))/2, y), shaped, font=font, fill=fill)

centered("بزمِ سخن", 112, title_font, gold)
draw.line((300,205,780,205), fill=gold, width=2)
for i, line in enumerate(poem.split("\n")):
    centered(line, 385 + i*125, poem_font, white)
draw.line((390,715,690,715), fill=gold, width=2)
centered(thought, 770, footer_font, gold)
centered("روزانہ اردو شاعری", 910, footer_font, white)

filename = f"{date_key}-{slot}.png"
img.save(out / filename)
caption = f"{poem.replace(chr(10), ' ')}\n\n{thought}\n\n#بزم_سخن #اردو_شاعری #اردو_ادب #شاعری #احساسات"
(out / f"{date_key}-{slot}.txt").write_text(caption, encoding="utf-8")
(out / "LATEST.txt").write_text(
    f"Generated: {date_key} {slot} (Pakistan time)\nImage: {filename}\n\n{caption}\n",
    encoding="utf-8"
)
print(f"Created output/{filename} and caption.")
