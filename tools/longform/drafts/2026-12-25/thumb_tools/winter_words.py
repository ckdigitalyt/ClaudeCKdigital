import sys; sys.path.insert(0,'/home/user/ClaudeCKdigital/tools/longform')
from thumbnail import font
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
S='/tmp/claude-0/s/380597085091/scratchpad/wn/'
def fit(t,w,h):
    s=260
    while True:
        f=font(s); b=f.getbbox(t)
        if b[2]-b[0]<=w and b[3]-b[1]<=h: return f,b
        s-=2
def make(src,out,lines):
    a=Image.open(src).convert('RGB'); W,H=a.size; w=int(W*.96); h=int(w*9/16); a=a.crop((W-w,max(0,(H-h)//2),W,max(0,(H-h)//2)+h)).resize((1280,720),Image.LANCZOS)
    a=ImageEnhance.Brightness(a).enhance(1.10); a=ImageEnhance.Contrast(a).enhance(1.05).filter(ImageFilter.UnsharpMask(1.4,45,2)).convert('RGBA')
    l=Image.new('RGBA',a.size); sh=Image.new('RGBA',a.size); d=ImageDraw.Draw(l); e=ImageDraw.Draw(sh)
    for t,x,y,w,h,c,bg in lines:
        if bg:
            d.rounded_rectangle((x,y,x+w,y+h),10,fill=(206,20,28)); f,b=fit(t,w-34,h-28); d.text((x+(w-b[2]-b[0])/2,y+(h-b[3]-b[1])/2),t,font=f,fill=c); continue
        f,b=fit(t,w,h); p=(x-b[0],y-b[1])
        e.text((p[0]+6,p[1]+8),t,font=f,fill=(0,0,0,220),stroke_width=13,stroke_fill=(0,0,0,220)); d.text(p,t,font=f,fill=c,stroke_width=11,stroke_fill=(0,0,0))
    a.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); a.alpha_composite(l); a.convert('RGB').save(out,quality=95)
Y,WH=(255,214,0),(255,255,255)
make(S+'p3/sheets/sheeter_raat/t7.jpg',S+'th_a.jpg',[('লেপ ছাড়া',30,26,430,118,WH,0),('শীতের রাত!',30,172,540,140,Y,0),('১৫০ বছর আগে',34,336,330,80,WH,1)])
make(S+'p2/sheets/sheeter_raat/t6.jpg',S+'th_b.jpg',[('লেপ ছাড়া',30,26,460,118,WH,0),('শীতের রাত!',30,172,580,146,Y,0),('১৫০ বছর আগে',34,342,330,80,WH,1)])
