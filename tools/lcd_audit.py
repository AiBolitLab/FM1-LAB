"""Extract LCD init tables from local sources and locate them in unchanged app images."""
import sys
sys.dont_write_bytecode=True
import re,json,tarfile
from pathlib import Path
from virtual_tests import ROOT,sha
GAMMA=bytes.fromhex('d00d140b0b073a44500813132d32')
def seq(text):
 match=re.search(r'LCD_SEQ\[\]\s*=\s*\{(.*?)\};',text,re.S)
 if not match:return None
 body=re.sub(r'/\*.*?\*/|//[^\n]*','',match[1],flags=re.S)
 data=bytes(int(t,0) for t in re.findall(r'0x[0-9a-fA-F]+|\b\d+\b',body));rows=[];i=0
 while i<len(data):
  cmd,n=data[i:i+2];arg=data[i+2:i+2+n];assert len(arg)==n
  rows.append(dict(command=hex(cmd),data=arg.hex(),wait_ms=arg[0] if cmd==0 else None));i+=2+n
 return data,rows
def main():
 out=ROOT/'output/analysis/lcd';out.mkdir(parents=True,exist_ok=True);rows=[]
 for p in (ROOT/'firmware').glob('*source.tar.gz'):
  with tarfile.open(p) as t:
   m=next(m for m in t.getmembers() if m.name.endswith('/firmware/src/lcd.c'))
   b=t.extractfile(m).read();(out/(p.name+'.lcd.c')).write_bytes(b);data,cmd=seq(b.decode())
   app=(ROOT/'firmware'/(p.name.replace('-source.tar.gz','-app.bin'))).read_bytes()
   rows.append(dict(source=p.name,source_sha256=sha(b),commands=cmd,table_app_offset=hex(app.find(data)),has_full_setup=any(x['command']=='0xe0' for x in cmd),gamma_offsets=[hex(i) for i in range(len(app)) if app.startswith(GAMMA,i)]))
 for rel in ('upstream/clipper-fm1/firmware/src/lcd.c','upstream/BEETLE/firmware/fm1-native/lcd.c'):
  b=(ROOT/rel).read_bytes();data,cmd=seq(b.decode());rows.append(dict(source=rel,source_sha256=sha(b),commands=cmd,has_full_setup=any(x['command']=='0xe0' for x in cmd)))
 for rel in ('FM-1_015','FM-1 (1)','FM-1+VA-102','fm1rack-1.66'):
  app=(ROOT/'output/unpacked'/rel/'app.trim.bin').read_bytes();r=dict(source=rel,gamma_offsets=[hex(i) for i in range(len(app)) if app.startswith(GAMMA,i)])
  at=app.find(bytes.fromhex('b2050c0c0c0033'));r['porch_table_offset']=hex(at)
  if rel in ('FM-1_015','FM-1+VA-102') and at>=0:
   # Vendor V15/Baud fixed-width records: cmd, count, 16 data bytes.
   records=[]
   for pos in range(at,at+18*24,18):
    cmd,n=app[pos:pos+2]
    if n>16:break
    records.append(dict(offset=hex(pos),command=hex(cmd),data=app[pos+2:pos+2+n].hex()))
    if cmd==0x21:break
   r['fixed_width_vendor_records']=records
  rows.append(r)
 (out/'tables.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 for r in rows:print(r['source'],r.get('has_full_setup'),r.get('table_app_offset'),r.get('gamma_offsets'))
if __name__=='__main__':main()
