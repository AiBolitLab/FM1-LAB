"""Verify experiment evidence and emit a compact machine-readable summary."""
import sys
sys.dont_write_bytecode=True
import json,csv,subprocess,struct
from pathlib import Path
from virtual_tests import ROOT,RESULTS,CASES,sha
from inspect_fwsc import codec
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def main():
 summary=dict(runner={},repositories={},cases=[],staging=[],integrity=[])
 for name in ('fm1-emu.exe','fm1-live.exe'):
  p=ROOT/'tools/emulator'/name;summary['runner'][name]=dict(sha256=sha(p.read_bytes()),version=subprocess.check_output([str(p),'--version'],text=True).strip())
 for p in (ROOT/'upstream').iterdir():
  if (p/'.git').exists():summary['repositories'][p.name]=subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()
 for row in csv.DictReader((ROOT/'evidence/input-hashes.csv').open(encoding='utf-8-sig')):
  p=ROOT/'firmware'/Path(row['File']).name;b=p.read_bytes();ok=sha(b).upper()==row['SHA256'].upper() and len(b)==int(row['Bytes']);assert ok
  summary['integrity'].append(dict(file=p.name,sha256=sha(b),matches_inventory=ok))
 for name in CASES:
  for chip in ('p25q80','uc25hq80'):
   folder=RESULTS/f'{name}-{chip}';boot=folder/'boot.json'
   if not boot.exists():continue
   d=dict(name=name,chip=chip,boot=read(boot))
   for label in ('color-save','save-probe','reboot','reboot-ui','usb-admission'):
    p=folder/(label+'.json')
    if p.exists():d[label]=read(p)
   if name.startswith('felucca'):
    vals=[]
    for label in ('boot','color-save','reboot'):
     p=folder/(label+'.ram.bin')
     if not p.exists():break
     b=p.read_bytes();assert b[0x7c114:0x7c118]==b'4TES';vals.append(struct.unpack_from('<I',b,0x7c118)[0])
    if len(vals)==3:
     expected=[0,1,0] if name=='felucca170' and chip=='uc25hq80' else [0,1,1]
     assert vals==expected,(name,chip,vals);d['palette_before_edit_reboot']=vals
   summary['cases'].append(d)
   p=folder/'staging-felucca184.json'
   if p.exists():
    s=read(p);final=s['final'];flash=(folder/(final['label']+'.flash.bin')).read_bytes();before=(folder/'boot.flash.bin').read_bytes();ota=(ROOT/'output/unpacked/felucca-1.8.4/ota.bin').read_bytes()
    verified=s['finish_check_sent'] and flash[0xe0020:0xe0020+len(ota)-32]==ota[32:]
    record=flash[0xe4f00:0xe4f70];crc=codec.crc16(record[2:80])==int.from_bytes(record[:2],'little')
    outside=flash[:0xe0000]==before[:0xe0000] and flash[0xe5000:]==before[0xe5000:]
    if name.startswith('felucca'):
     if name=='felucca170' and chip=='uc25hq80':assert not verified and outside
     else:assert verified and crc and outside
    summary['staging'].append(dict(name=name,chip=chip,target='felucca184',finish_check_sent=s['finish_check_sent'],payload_matches=verified,record_crc80_ok=crc,outside_staging_unchanged=outside,requests=len([m for m in final['messages'] if 'request_addr'in m]),changed_sectors=final['changed_sectors']))
 summary['saved_flash_old_new_equal']={}
 for name,label in (('felucca170','color-save'),('felucca182','color-save'),('felucca184','color-save'),('stock15','save-probe'),('stock16','save-probe'),('baud102','save-probe'),('mod165','save-probe'),('mod166','save-probe')):
  files=[RESULTS/f'{name}-{c}'/(label+'.flash.bin') for c in ('p25q80','uc25hq80')]
  if all(p.exists() for p in files):summary['saved_flash_old_new_equal'][name]=files[0].read_bytes()==files[1].read_bytes()
 (RESULTS/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 print('Verified',len(summary['cases']),'boot cases;',sum('palette_before_edit_reboot'in d for d in summary['cases']),'settings round trips;',sum(d['payload_matches'] for d in summary['staging']),'exact OTA staging payloads;',len(summary['integrity']),'unchanged originals')
 print('Old/new saved flash equality:',summary['saved_flash_old_new_equal'])
if __name__=='__main__':main()
