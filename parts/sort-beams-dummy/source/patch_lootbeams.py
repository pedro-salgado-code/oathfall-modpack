"""Loot Beams Refork 3.4.7 calls a Simply Swords method that 1.70.2 no longer has, and the game crashes when a Simply Swords item drops.
This renames the mod id that switches that part on, so it never starts. MIT license."""
import zipfile
import sys
src,out=sys.argv[1:3]  # original jar from CurseForge 1150640/8358513, patched jar
C='me/clefal/lootbeams/compat/multiversion_compat/SimpleSwordCompatModule.class'
z=zipfile.ZipFile(src); o=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for i in z.infolist():
    d=z.read(i)
    if i.filename==C:
        old=b'\x01\x00\x0csimplyswords'; assert d.count(old)==1; d=d.replace(old,b'\x01\x00\x0csimplysword_')
    o.writestr(i,d)
o.close()
