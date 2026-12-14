"""Makes assets/img/og-default.jpg, the share image (1200x630). Run from repo root."""
from PIL import Image, ImageDraw, ImageFont
W,H=1200,630
bg=Image.new("RGB",(W,H),(11,11,13))
ph=Image.open("assets/img/theophilus.jpg").convert("RGB")
s=H*1.25/ph.height; ph=ph.resize((int(ph.width*s),int(ph.height*s)))
ph=ph.crop((0,int(ph.height*0.06),ph.width,int(ph.height*0.06)+H))
mask=Image.new("L",ph.size,0); md=ImageDraw.Draw(mask)
for x in range(ph.width):
    a=min(255,int(255*min(1,x/(ph.width*0.45)))); md.line([(x,0),(x,H)],fill=a)
bg.paste(ph,(W-ph.width,0),mask)
d=ImageDraw.Draw(bg)
serif=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",78)
sans=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",30)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",24)
d.text((70,200),"Theophilus",font=serif,fill=(236,233,226))
d.text((72,300),"Web3Theo",font=sans,fill=(34,181,160))
d.text((72,360),"Web3 content creator,",font=sans,fill=(200,197,190))
d.text((72,400),"writer & builder",font=sans,fill=(200,197,190))
d.text((72,540),"web3theo-green.vercel.app",font=small,fill=(150,147,140))
bg.save("assets/img/og-default.jpg",quality=86)
