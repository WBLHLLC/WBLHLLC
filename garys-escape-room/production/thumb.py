import render2 as V, math
from PIL import Image, ImageDraw, ImageFont
B=V.BOLD; INK=V.INK
def txt(d,xy,s,size,fill,anchor="mm",sw=10):
    d.text(xy,s,font=ImageFont.truetype(B,size),fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=INK)
# ---- landscape 1280x720
room=V.conf_room(0).crop((0,380,1080,988)).resize((1280,720))
im=room.copy(); im.alpha_composite(Image.new("RGBA",im.size,(0,0,0,70)))
V.place(im,V.char("boss",0.5,"point","shock",hand=1),330,960,1.6)
d=ImageDraw.Draw(im)
kx,ky=330+(214-210)*1.6,960-(620-172)*1.6
d.ellipse([kx-70,ky-55,kx+70,ky+55],outline=(255,40,40),width=12)
d.line([kx+70,ky-40,kx+160,ky-120],fill=(255,40,40),width=12); d.polygon([(kx+160,ky-120),(kx+120,ky-118),(kx+158,ky-82)],fill=(255,40,40))
txt(d,(900,250),"HE LOCKED",118,(255,220,40)); txt(d,(900,380),"US IN",150,(255,255,255))
txt(d,(900,500),"(team building)",54,(255,255,255),sw=6)
im.convert("RGB").save("thumb_1280x720.png")
# ---- vertical cover 1080x1920
im=V.conf_room(0); im.alpha_composite(Image.new("RGBA",im.size,(0,0,0,60)))
V.place(im,V.char("boss",0.5,"point","shock",hand=1),540,1700,2.2)
d=ImageDraw.Draw(im)
kx,ky=540+(214-210)*2.2,1700-(620-172)*2.2
d.ellipse([kx-90,ky-70,kx+90,ky+70],outline=(255,40,40),width=14)
txt(d,(540,260),"MY BOSS TURNED",92,(255,255,255)); txt(d,(540,380),"THE OFFICE INTO AN",80,(255,255,255)); txt(d,(540,510),"ESCAPE ROOM",120,(255,220,40))
im.convert("RGB").save("cover_1080x1920.png")
