from PIL import Image,ImageDraw,ImageFont
import zipfile,io,glob
F=lambda s,b='': ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%b,s)
def tex(jar,p):
    im=Image.open(io.BytesIO(zipfile.ZipFile(glob.glob(jar)[0]).read(p))).convert('RGBA'); w=im.width; return im.crop((0,0,w,w))
lne=lambda n:tex('/home/user/w/lne/lne.jar','assets/lne_wizards/textures/item/%s.png'%n)
ew=lambda n:tex('/home/user/w/srv/mods/elemental_wiz*.jar','assets/elemental_wizards_rpg/textures/item/weapons/staves/%s.png'%n)
ars=lambda n:tex('/home/user/w/srv/mods/arsenal-*.jar','assets/arsenal/textures/item/%s.png'%n)
W=1795
def cards(rows,out,title):
    s=Image.new('RGB',(W,80+len(rows)*340),(30,31,40)); d=ImageDraw.Draw(s)
    d.text((24,22),title,font=F(32,'-Bold'),fill='white')
    for r,(head,items) in enumerate(rows):
        y=80+r*340; d.text((24,y),head,font=F(24,'-Bold'),fill=(255,214,120))
        for i,(name,sub,im) in enumerate(items):
            x=24+i*295
            d.rounded_rectangle((x,y+36,x+280,y+326),14,fill=(48,50,64))
            big=im.resize((224,224),Image.NEAREST); s.paste(big,(x+28,y+44),big)
            d.text((x+140,y+282),name,font=F(19,'-Bold'),fill='white',anchor='mm')
            d.text((x+140,y+308),sub,font=F(16),fill=(175,180,200),anchor='mm')
    s.save(out,quality=92)
cards([
 ('Water, wind, earth: what you can get now',[('Netherite Aqua Staff','water',ew('staff_netherite_aqua')),('Netherite Wind Staff','wind',ew('staff_netherite_wind')),('Netherite Terra Staff','earth',ew('staff_netherite_terra')),('Valkyrie staff','water, wind, earth',ew('staff_aether')),("Avatar's Staff",'water, wind, earth',ew('unique_staff_1'))]),
 ('For comparison: some fire, frost and arcane legendaries you already have',[('Endless Winter','frost, arcane',ars('unique_staff_damage_6')),('Draconic Battle Staff','fire, arcane',ars('unique_staff_damage_3')),("Antonidas's Staff",'fire, arcane',ars('unique_staff_damage_2')),("Gargoyle's Bite",'fire, frost',ars('unique_staff_damage_4')),('Nexus Key','frost, arcane',ars('unique_staff_damage_1'))]),
],'/home/user/w/staffs-now.jpg','Staffs in the pack today')
cards([
 ('A. Ready-made mod (LNE Wizards). Each staff has its own special power',[("Tidecaller's Staff",'water: exploding bubbles',lne('elder_guardian_staff_aqua')),('Zephyrwing Staff','wind: air burst',lne('ender_dragon_staff_wind')),('Seismic Staff','earth: giant rock',lne('wither_staff_terra')),('Netherflame Staff','fire: flame rush',lne('wither_staff_fire')),('Everfrost Staff','frost: ice beam',lne('glacial_staff_frost')),('Arcane Dragon Staff','arcane: falling star',lne('ender_dragon_staff_arcane'))]),
 ('B. New ones we make ourselves (first drawings, can be changed)',[('Leviathan Crest','water',Image.open('leviathan.png')),('Abyssal Trident','water',Image.open('abyss.png')),('Stormwing','wind',Image.open('stormwing.png')),('Worldroot','earth',Image.open('worldroot.png')),('Heartbloom','nature',Image.open('heartbloom.png'))]),
],'/home/user/w/staffs-new.jpg','New legendary staffs: choices')
