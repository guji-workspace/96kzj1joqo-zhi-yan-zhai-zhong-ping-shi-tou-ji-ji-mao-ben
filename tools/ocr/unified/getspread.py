import json,subprocess,struct,zlib,sys
ents=json.load(open('/tmp/ia/tz_entries.json')); url="https://archive.org/download/hongloumeng-jimao-taozhu/hongloumeng-jimao-taozhu_jp2.zip"
def get(idx):
    e=[x for x in ents if x[0].endswith('_%04d.jp2'%idx)]
    if not e: return None
    e=e[0]; off=e[4]
    raw=subprocess.run(['curl','-s','-L','-r','%d-%d'%(off,off+30+300+e[2]),url],capture_output=True).stdout
    n,m=struct.unpack('<HH',raw[26:30]); d=zlib.decompressobj(-15).decompress(raw[30+n+m:30+n+m+e[2]])
    open('/tmp/ia/sp%04d.jp2'%idx,'wb').write(d); return '/tmp/ia/sp%04d.jp2'%idx
if __name__=='__main__':
    for i in map(int,sys.argv[1:]): print(i,get(i))
