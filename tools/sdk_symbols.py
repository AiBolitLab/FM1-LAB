"""Read ar / ELF32 symbol tables with stdlib; no toolchain required."""
import struct,json,re
from pi32_lab import ROOT
def cstr(b,o): return b[o:].split(b'\0')[0].decode('utf-8','replace')
def objects(blob):
    assert blob[:8]==b'!<arch>\n'; pos=8; names=b''
    while pos+60<=len(blob):
        h=blob[pos:pos+60]; size=int(h[48:58]); name=h[:16].decode().strip(); body=blob[pos+60:pos+60+size]; pos+=60+size+(size&1)
        if name=='//': names=body; continue
        if name.startswith('/') and name[1:].isdigit(): name=names[int(name[1:]):].split(b'/\n')[0].decode()
        if body.startswith(b'\x7fELF'): yield name.rstrip('/'),body
def symbols(b):
    assert b[4:6]==b'\x01\x01'
    shoff=struct.unpack_from('<I',b,32)[0]; shsize,count,shstr=struct.unpack_from('<HHH',b,46)
    sections=[struct.unpack_from('<10I',b,shoff+i*shsize) for i in range(count)]
    names=b[sections[shstr][4]:sections[shstr][4]+sections[shstr][5]]
    for sh in sections:
        if sh[1]!=2: continue
        strings=sections[sh[6]]; strings=b[strings[4]:strings[4]+strings[5]]
        for at in range(sh[4],sh[4]+sh[5],sh[9] or 16):
            name,value,size,info,other,idx=struct.unpack_from('<IIIBBH',b,at)
            if not (0<idx<len(sections)) or not size: continue
            sec=sections[idx]; data=b[sec[4]+value:sec[4]+value+size]
            yield dict(name=cstr(strings,name),value=value,size=size,section=cstr(names,sec[0]),type=info&15),data
if __name__=='__main__':
    out=ROOT/'output/analysis/sdk'; out.mkdir(parents=True,exist_ok=True); rows=[]
    for p in (ROOT/'upstream/fm1_open/sdk/lib').glob('*.a'):
        for obj,b in objects(p.read_bytes()):
            for sym,data in symbols(b):
                if not re.search(r'norflash|jedec|spi.*(read|init)|flash.*(init|read|id)|^sdfile_init$',sym['name'],re.I): continue
                sym.update(archive=p.name,object=obj); rows.append(sym)
                if sym['type']==2: (out/(sym['name']+'.bin')).write_bytes(data)
    (out/'symbols.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    print(json.dumps(rows,indent=1))
