"""Run supplied Windows CPU emulator headlessly. Inputs unchanged; all state in output.
No device, USB, MIDI host connection, downloads, compiler or flashing tools.
Usage: python tools/virtual_tests.py boot [--only NAME] [--ms 1800]
       python tools/virtual_tests.py run NAME CHIP LABEL --keys SCRIPT --ms 4000
Each case keeps its own emulated flash, RAM, framebuffer, commands, logs and hashes.
"""
import sys,os,json,hashlib,subprocess,time,argparse,re,zlib,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RESULTS=Path(os.environ.get('FM1LAB_RESULTS_DIR',str(ROOT/'output/experiments'))).resolve()
CASES={
 'felucca170':('firmware/felucca-1.7.0.fwsc',0x15137),
 'felucca182':('firmware/felucca-1.8.2.fwsc',0x1519b),
 'felucca184':('firmware/felucca-1.8.4.fwsc',0x151ac),
 'stock15':('firmware/FM-1_015.fwsc',None),
 'stock16':('firmware/FM-1 (1).fwsc',None),
 'baud102':('firmware/FM-1+VA-102.fwsc',None),
 'mod166':('upstream/MODFM1/prebuilt/modfm1-1.66/fm1rack-1.66.fwsc',None),
 'mod165':('upstream/MODFM1/prebuilt/fm1rack-u65/fm1rack-u65.fwsc',None),
 'beetle183':('upstream/BEETLE/BEETLE-V1.8.3.fwsc',None),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def ppm_png(path):
 b=path.read_bytes();m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s',b);assert m,'PPM header'
 w,h=map(int,m.groups());pixels=b[m.end():];assert len(pixels)==w*h*3
 def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+pixels[i:i+w*3] for i in range(0,len(pixels),w*3))))+chunk(b'IEND',b'')
 path.with_suffix('.png').write_bytes(png)
def execute(name,chip,label,ms=1800,keys='',trace=True,extra_env=None):
 p,gate=CASES[name]; folder=RESULTS/f'{name}-{chip}';folder.mkdir(parents=True,exist_ok=True);(folder/'work').mkdir(exist_ok=True)
 flash=folder/'flash.bin'; before=flash.read_bytes() if flash.exists() else None
 prefix=folder/label; env=os.environ.copy()
 # Remove inherited emulator settings so each recorded case is self-contained.
 for k in list(env):
  if k.startswith('FM1_'):del env[k]
 env.update(FM1_BENCH_NOKEYS='1',FM1_WARMUP_MS='0',FM1_DUMPRAM=str(prefix)+'.ram.bin',FM1_BENCH_PANEL=str(prefix)+'.ppm',FM1_BENCH_JSON=str(prefix)+'.speed.json')
 if trace:env['FM1_FLASH_TRACE']='1'
 if keys:
  env.pop('FM1_BENCH_NOKEYS',None);env['FM1_BENCH_KEYS']=keys
 if extra_env:env.update(extra_env)
 cmd=[str(ROOT/'tools/emulator/fm1-live.exe'),'--fwsc',str(ROOT/p),'--flash-chip',chip,'--flash',str(flash),'--midi','none','--bench',str(ms)]
 start=time.monotonic()
 with (Path(str(prefix)+'.log')).open('wb') as log:
  try:r=subprocess.run(cmd,cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240);rc=r.returncode
  except subprocess.TimeoutExpired:rc='timeout'
 after=flash.read_bytes() if flash.exists() else None
 ram=Path(str(prefix)+'.ram.bin');ram=ram.read_bytes() if ram.exists() else b''
 changed=[]
 if before is not None and after is not None:
  changed=[hex(i) for i in range(0,min(len(before),len(after)),4096) if before[i:i+4096]!=after[i:i+4096]]
 if after is not None:Path(str(prefix)+'.flash.bin').write_bytes(after)
 result=dict(name=name,chip=chip,label=label,requested_ms=ms,keys=keys,command=cmd,env={k:v for k,v in env.items() if k.startswith('FM1_')},returncode=rc,elapsed_seconds=round(time.monotonic()-start,3),input_sha256=sha((ROOT/p).read_bytes()),flash_sha256=sha(after) if after is not None else None,flash_bytes=len(after) if after else 0,changed_sectors=changed,gate=ram[gate] if gate is not None and len(ram)>gate else None,ram_bytes=len(ram))
 if name in ('stock15','baud102') and len(ram)>0x225d0:result.update(jedec=hex(int.from_bytes(ram[0x225cc:0x225d0],'little')),capacity=int.from_bytes(ram[0x225c8:0x225cc],'little'))
 text=Path(str(prefix)+'.log').read_text(encoding='utf-8',errors='replace')
 result['flash_commands']={op:sum(1 for l in text.splitlines() if l.startswith('flash cmd '+op+' ')) for op in ('9f','05','35','06','20','d8','02')}
 result['error_lines']=[l for l in text.splitlines() if any(s in l.lower() for s in ('fault','unknowninstruction','panic','error:','halt'))][-8:]
 Path(str(prefix)+'.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 if Path(str(prefix)+'.ppm').exists():ppm_png(Path(str(prefix)+'.ppm'))
 print(json.dumps({k:v for k,v in result.items() if k in ('name','chip','label','returncode','elapsed_seconds','gate','jedec','capacity','changed_sectors','flash_commands','error_lines')},ensure_ascii=False),flush=True)
 return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest='mode',required=True)
 boot=sub.add_parser('boot');boot.add_argument('--only',choices=CASES);boot.add_argument('--ms',type=int,default=1800)
 run=sub.add_parser('run');run.add_argument('name',choices=CASES);run.add_argument('chip',choices=('p25q80','uc25hq80'));run.add_argument('label');run.add_argument('--ms',type=int,default=4000);run.add_argument('--keys',default='')
 a=parser.parse_args()
 if a.mode=='boot':
  for name in ([a.only] if a.only else list(CASES)[:6]):
   for chip in ('p25q80','uc25hq80'):execute(name,chip,'boot',a.ms)
 else:execute(a.name,a.chip,a.label,a.ms,a.keys)
