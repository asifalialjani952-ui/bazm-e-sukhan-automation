from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen, Request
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
img = Image.new("RGB", (W, H))
pixels = img.load()
top, bottom = (16, 28, 62), (91, 37, 91)
for y in range(H):
    t = y / (H - 1)
    c = tuple(int(top[i] * (1-t) + bottom[i] * t) for i in range(3))
    for x in range(W):
        pixels[x, y] = c

draw = ImageDraw.Draw(img)
gold, white = (245, 211, 145), (255, 250, 240)
draw.rounded_rectangle((48,48,1032,1032), radius=38, outline=gold, width=4)
draw.rounded_rectangle((66,66,1014,1014), radius=30, outline=(255,255,255), width=1)
title_font = ImageFont.truetype(str(font_path), 46)
poem_font = ImageFont.truetype(str(font_path), 64)
footer_font = ImageFont.truetype(str(font_path), 34)

def centered(text, y, font, fill):
    shaped = get_display(arabic_reshaper.reshape(text))
    box = draw.textbbox((0,0), shaped, font=font, direction="rtl")
    draw.text(((W-(box[2]-box[0]))/2, y), shaped, font=font, fill=fill, direction="rtl")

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
