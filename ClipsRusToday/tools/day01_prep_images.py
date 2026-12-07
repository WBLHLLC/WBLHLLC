import sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
crops = {"12020":(0.03,0.02,0.97,0.88),"12013":(0.17,0.11,0.80,0.83),"12018":(0.03,0.03,0.97,0.97),
         "38043":(0.08,0.04,0.92,0.92),"06823":(0.08,0.07,0.92,0.93),"12028":(0.03,0.08,0.97,0.95)}
order = {"12020":1,"12013":2,"12018":3,"38043":4,"06823":5,"12028":8}
def crop(k):
    im = Image.open(f"{src}/{k}.jpg").convert("RGB"); w,h = im.size; l,t,r,b = crops[k]
    return im.crop((int(l*w),int(t*h),int(r*w),int(b*h)))
for k,n in order.items():
    crop(k).save(f"{out}/day01-{n}.jpg", quality=95)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def card(base, lines, dst):
    im = crop(base).resize((1080,1920)).filter(ImageFilter.GaussianBlur(18)).point(lambda p:int(p*0.35))
    d = ImageDraw.Draw(im); y = 520
    for txt,size,col in lines:
        f = ImageFont.truetype(F,size); x = (1080-d.textlength(txt,font=f))/2
        d.text((x,y),txt,font=f,fill=col,stroke_width=6,stroke_fill=(0,0,0)); y += int(size*1.35)
    im.save(dst, quality=95)
card("12018",[("FIRST COUNT",54,(220,210,190)),("4,000",160,(255,255,255)),("LATER ESTIMATES",54,(220,210,190)),("UP TO 12,000",104,(255,200,80))],f"{out}/day01-6.jpg")
card("12013",[("1956",180,(255,200,80)),("CLEAN AIR ACT",92,(255,255,255)),("passed by Parliament",56,(220,210,190))],f"{out}/day01-7.jpg")
