import sys,time,pathlib,shutil,re
sys.path.insert(0,'/tmp/verify')
from game import Server; from release import Release
name,port,fix,secs=sys.argv[1],int(sys.argv[2]),sys.argv[3]=='fix',int(sys.argv[4])
s=Server(name,port); s.new_world(); s.put(Release.named('0.9.0')); (s.dir/'hammer-on').unlink(missing_ok=True)
shutil.copy('/tmp/out/diag.jar',s.dir/'mods')
if fix: shutil.copy('/tmp/out/oathfall-stable-1.0.0.jar',s.dir/'mods')
t=time.time()
try:
    s.start(); print(name,'started',round(time.time()-t))
    try:
        for i in range(4): s.do(f"forceload add {i*600+100} 100 {i*600+340} 340")
        time.sleep(secs)
        (s.dir/'hammer-on').touch(); time.sleep(40)
        print(name,'alive after hammer:', s.do('list'))
    except Exception as e: print(name,'server gone',repr(e))
    print(s.troubles()); print(re.findall(r'DIAG (?:tr|h).*',s.text())); print('offthread stacks',s.text().count('DIAG OFFTHREAD'))
finally: s.kill()
