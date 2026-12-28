"""The trail picture: bright at the tip (top), fading to the handle, with streaks that run along the swing. Opacity equals brightness, for Bliss."""
import random,struct,zlib,sys
random.seed(7); W,H=32,32
row=[]
for y in range(H):
    t=1-y/(H-1); edge=1 if y in(1,2) else .55 if y==0 else 0
    row.append(max(edge,min(1,(t**1.6)*(.45+.55*random.random()))))
row[-1]=0
raw=b''.join(b'\0'+b''.join(bytes([int(255*max(0,row[y]*(1-.35*(x/W)*(y%3))))]*4) for x in range(W)) for y in range(H))
c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
open(sys.argv[1],'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',W,H,8,6,0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b''))
