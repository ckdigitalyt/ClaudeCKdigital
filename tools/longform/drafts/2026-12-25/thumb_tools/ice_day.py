"""Ice thumbnail by day from the video's own pictures: "ice came from America". usage: ice_day.py PICTURE_DIR OUT_DIR"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from thumbnail import font  # noqa: E402

D, O = Path(sys.argv[1]), Path(sys.argv[2])
O.mkdir(parents=True, exist_ok=True)
Y, WH = (255, 214, 0), (255, 255, 255)


def blue(a, box):
    """Make the ice block inside box (fractions of the picture) colder and brighter."""
    W, H = a.size
    m = Image.new("L", a.size)
    ImageDraw.Draw(m).polygon([(int(x * W), int(y * H)) for x, y in box], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(6))
    b = Image.blend(ImageEnhance.Brightness(a).enhance(1.3), Image.new("RGB", a.size, (90, 200, 255)), .3)
    return Image.composite(b, a, m)


def make(name, pic, crop, lines, boxes=(), ice=None, plain=False):
    a = Image.open(D / f"{pic}.jpg").convert("RGB")
    if ice:
        a = blue(a, ice)
    W, H = a.size
    x, y, w = crop
    a = a.crop((int(x * W), int(y * H), int((x + w) * W), int(y * H + w * W * 9 / 16))).resize((1280, 720), Image.LANCZOS)
    if not plain:
        a = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(a).enhance(1.06)).enhance(1.08)).enhance(1.08)
    a = a.filter(ImageFilter.UnsharpMask(1.4, 50, 2)).convert("RGBA")
    lay, sh = Image.new("RGBA", a.size), Image.new("RGBA", a.size)
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for t, x0, top, width, c in lines:
        s = 240
        while font(s).getbbox(t)[2] - font(s).getbbox(t)[0] > width:
            s -= 2
        f = font(s)
        b = f.getbbox(t)
        p = (x0 - b[0], top - b[1])
        ds.text((p[0] + 6, p[1] + 8), t, font=f, fill=(0, 0, 0, 230), stroke_width=14, stroke_fill=(0, 0, 0, 230))
        d.text(p, t, font=f, fill=c, stroke_width=11, stroke_fill=(0, 0, 0))
    for t, x0, y0, w0, h0 in boxes:
        d.rounded_rectangle((x0, y0, x0 + w0, y0 + h0), 10, fill=(206, 20, 28))
        s = 120
        while font(s).getbbox(t)[2] > w0 - 34 or font(s).getbbox(t)[3] - font(s).getbbox(t)[1] > h0 - 26:
            s -= 2
        b = font(s).getbbox(t)
        d.text((x0 + (w0 - b[2] - b[0]) / 2, y0 + (h0 - b[3] - b[1]) / 2), t, font=font(s), fill=WH)
    a.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    a.alpha_composite(lay)
    a.convert("RGB").save(O / f"{name}.jpg", quality=95)


make("day_men", "s03", (0, 0, 1), [("বরফ আসতো", 24, 20, 470, WH), ("আমেরিকা থেকে!", 530, 16, 720, Y)], [("১৮৩৩ সাল", 24, 150, 270, 78)],
     [(.06, .585), (.2, .54), (.365, .565), (.362, .81), (.2, .885), (.058, .81)])
make("day_crowd", "s01", (0, .0, 1), [("বরফ আসতো", 24, 30, 390, WH), ("আমেরিকা", 850, 24, 400, Y), ("থেকে!", 900, 170, 290, Y)], [("১৮৩৩ সাল", 24, 150, 270, 78)])
make("day_porter", "t7", (0, 0, 1), [("বরফ আসতো", 24, 24, 420, WH), ("আমেরিকা", 24, 440, 390, Y), ("থেকে!", 24, 575, 270, Y)])
make("day_crowd_ice", "s01ice", (0, 0, 1), [("বরফ আসতো", 24, 26, 390, WH), ("আমেরিকা", 850, 24, 400, Y), ("থেকে!", 900, 170, 290, Y)], [("১৮৩৩ সাল", 24, 160, 270, 78)])
make("day_porters_ice", "t42", (.02, .0, .96), [("বরফ আসতো", 24, 30, 500, WH), ("আমেরিকা", 860, 26, 396, Y), ("থেকে!", 900, 168, 290, Y)], [("১৮৩৩ সাল", 24, 176, 270, 78)])
make("day_porters_two", "t45", (.05, .06, .9), [("বরফ আসতো", 24, 30, 420, WH), ("আমেরিকা", 850, 26, 406, Y), ("থেকে!", 895, 168, 290, Y)], [("১৮৩৩ সাল", 24, 168, 270, 78)])
for n in ("natural", "brown"):                       # graded by ice_oldphoto.py
    if (D / f"{n}.jpg").exists():
        make(f"old_{n}", n, (.05, .06, .9), [("বরফ আসতো", 24, 30, 420, WH), ("আমেরিকা", 850, 26, 406, Y), ("থেকে!", 895, 168, 290, Y)], [("১৮৩৩ সাল", 24, 168, 270, 78)], plain=True)
