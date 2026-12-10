"""Scripted USB-MIDI inside supplied emulator only. Never opens OS MIDI/USB devices.
Probe identity and update admission; optionally replay bounded package reads.
No invocation of fm1_install or a physical-device transport.
"""
import sys,os,subprocess,time,json,re,argparse,hashlib
from pathlib import Path
from virtual_tests import ROOT,RESULTS,CASES,sha,ppm_png
HS=bytes.fromhex('f0003245000000407ff7')
START=bytes.fromhex('f02224357ff7')
def pack7(data):
 out=bytearray();acc=bits=0
 for b in data:
  acc|=b<<bits;bits+=8
  while bits>=7:out.append(acc&127);acc>>=7;bits-=7
 if bits:out.append(acc&127)
 return bytes(out)
def unpack7(data):
 out=bytearray();acc=bits=0
 for b in data:
  acc|=(b&127)<<bits;bits+=7
  while bits>=8:out.append(acc&255);acc>>=8;bits-=8
 return bytes(out)
def response(addr,data,flags=0):
 n=len(data);body=bytearray([0,0x59,0x30,(n+8)&255,(n+8)>>8,0,flags])+addr.to_bytes(4,'little')+bytes([n&255,n>>8,0])+data
 body.append(~sum(body[6:])&255);return b'\xf0'+pack7(body)+b'\xf7'
def logical(raw):return b''.join(raw[i*48:i*48+47] for i in range(20))+raw[960:]
def run(name,chip,label='usb-admission',schedule=None,ms=5500,verbose=True,extra_env=None):
 folder=RESULTS/f'{name}-{chip}';folder.mkdir(parents=True,exist_ok=True);(folder/'work').mkdir(exist_ok=True)
 # An isolated clone of the clean boot snapshot. Never contaminate persistence-test state.
 backing=folder/(label+'.flash.bin');seed=folder/'boot.flash.bin'
 if seed.exists():backing.write_bytes(seed.read_bytes())
 before=backing.read_bytes() if backing.exists() else None
 schedule=schedule if schedule is not None else [(1800,HS),(2200,START)]
 script=folder/(label+'.usb.txt');script.write_text(';'.join(f'{t}:{msg.hex()}' for t,msg in schedule),encoding='ascii')
 env={k:v for k,v in os.environ.items() if not k.startswith('FM1_')}
 env.update(FM1_USB_SEND='@'+str(script),FM1_DUMPRAM=str(folder/(label+'.ram.bin')),FM1_FLASH_TRACE='1',FM1_BENCH_KEYS='')
 if extra_env:env.update(extra_env)
 cmd=[str(ROOT/'tools/emulator/fm1-live.exe'),'--fwsc',str(ROOT/CASES[name][0]),'--midi','none','--flash-chip',chip,'--flash',str(backing),'--usb','--shot',str(ms),'--lcd-only']
 t=time.monotonic()
 with (folder/(label+'.log')).open('wb') as log:
  p=subprocess.run(cmd,cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
 elapsed=time.monotonic()-t;log=(folder/(label+'.log')).read_text(encoding='utf-8',errors='replace')
 messages=[]
 for m in re.finditer(r'\[\s*(\d+) ms\] usb in:\s+([0-9a-f ]+)',log):
  wire=bytes.fromhex(m[2]);payload=unpack7(wire[1:-1]);d=dict(ms=int(m[1]),wire=wire.hex(),payload=payload.hex())
  if len(payload)==15 and payload[:3]==b'\x00Y0':d.update(request_addr=int.from_bytes(payload[7:11],'little'),request_len=int.from_bytes(payload[11:14],'little'),flags=payload[6])
  if payload[:3]==b'\x00Y\x11':d['identity']=payload[6:33].rstrip(b'\0').decode('ascii','replace')
  messages.append(d)
 after=backing.read_bytes() if backing.exists() else b''
 result=dict(name=name,chip=chip,label=label,returncode=p.returncode,elapsed_seconds=round(elapsed,3),command=cmd,schedule=[(t,m.hex()) for t,m in schedule],messages=messages,changed_sectors=[hex(i) for i in range(0,len(after),4096) if before and before[i:i+4096]!=after[i:i+4096]],flash_sha256=sha(after),events=[l for l in log.splitlines() if 'usb:' in l or 'halt' in l.lower() or 'fault' in l.lower()][-12:])
 (folder/(label+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 pp=folder/'work/lcd.ppm'
 if pp.exists():dest=folder/(label+'.ppm');dest.write_bytes(pp.read_bytes());ppm_png(dest)
 if verbose:print(json.dumps({k:v for k,v in result.items() if k not in ('command','schedule')},ensure_ascii=False),flush=True)
 return result
def stage(name,chip,target='felucca184',max_rounds=64):
 image=logical((ROOT/CASES[target][0]).read_bytes());schedule=[(1800,HS),(2200,START)];rounds=[];finished=False
 for i in range(max_rounds):
  r=run(name,chip,f'stage-{target}-{i:02d}',schedule, max(2800,schedule[-1][0]+550),False)
  requests=[m for m in r['messages'] if 'request_addr' in m];pending=[m for m in requests if m['ms']>=schedule[-1][0]]
  rounds.append(dict(round=i,requests=len(requests),changed_sectors=r['changed_sectors'],label=r['label']))
  if finished or not pending:
   print(name,chip,'staging stopped',i,'requests',len(requests),'finish_check_sent',finished,flush=True);break
  req=pending[-1];addr,n=req['request_addr'],req['request_len'];assert n<=512
  print(name,chip,'staging',i,hex(addr),n,flush=True)
  if addr==0xe0000000:data=(b'success\0'+bytes(n))[:n];finished=True
  elif addr+n<=len(image):data=image[addr:addr+n]
  else:raise ValueError(f'Unexpected bounded request {addr:#x}+{n}')
  schedule.append((req['ms']+40,response(addr,data,req['flags'])))
 folder=RESULTS/f'{name}-{chip}'
 summary=dict(name=name,chip=chip,target=target,target_sha256=sha((ROOT/CASES[target][0]).read_bytes()),finish_check_sent=finished,rounds=rounds,final=r)
 (folder/f'staging-{target}.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');return summary
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('name',choices=CASES);p.add_argument('chip',choices=('p25q80','uc25hq80'));a=p.parse_args();run(a.name,a.chip)
