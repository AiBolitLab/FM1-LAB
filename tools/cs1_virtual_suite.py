"""CPU tests of built CS-1 packages. Only supplied emulator, --midi none."""
import argparse, json, os, struct, sys
from pathlib import Path
sys.dont_write_bytecode=True
import virtual_tests as vt
import virtual_usb as vu
ROOT=vt.ROOT
OUT=ROOT/'output/cs1-stage4'
def symbols(path):
    b=path.read_bytes(); shoff=struct.unpack_from('<I',b,32)[0]; size,count,_=struct.unpack_from('<HHH',b,46)
    sections=[struct.unpack_from('<10I',b,shoff+i*size) for i in range(count)]; result={}
    for sh in sections:
        if sh[1]!=2:continue
        st=sections[sh[6]];strings=b[st[4]:st[4]+st[5]]
        for at in range(sh[4],sh[4]+sh[5],sh[9] or 16):
            name,value,n,info,other,idx=struct.unpack_from('<IIIBBH',b,at)
            if idx and name:result[strings[name:].split(b'\0')[0].decode()]=dict(address=value,size=n)
    return result
def configure(dest):
    vt.RESULTS=dest;vu.RESULTS=dest
    for name in ('baseline','adapted'):
        s=symbols(OUT/name/'build/cs1.elf')
        vt.CASES[name]=(f'output/cs1-stage4/{name}/build/cs1.fwsc',s['flash_ok']['address']-0x1c00000)
        (OUT/f'{name}-symbols.json').write_text(json.dumps(s,indent=2))
def state(dest,name,chip,label):
    s=symbols(OUT/name/'build/cs1.elf');b=(dest/f'{name}-{chip}'/f'{label}.ram.bin').read_bytes()
    result={}
    for key in ('set','bank','flash_ok','bank_ok','save_arm','recovery_active','fm1_ms','dirty'):
        if key not in s: continue  # optimized-out bookkeeping has no RAM address
        sym=s[key];at=sym['address']-0x1c00000;data=b[at:at+sym['size']]
        result[key]=data.hex() if key in ('set','bank') else int.from_bytes(data,'little')
    result['oct_plus2']=bytes.fromhex(result['set'])[1]
    (dest/f'{name}-{chip}'/f'{label}.state.json').write_text(json.dumps(result,indent=2))
    return result
def persistence(dest):
    if any((dest/f'{name}-{chip}'/'boot.json').exists() for name in ('baseline','adapted') for chip in ('p25q80','uc25hq80')):
        raise SystemExit('Persistence requires a fresh destination; existing case state is never reused')
    # OCT+ changes an explicit setting 2 -> 3; SAVE twice stores slot U01.
    keys='1800:1,1900:1^,2400:9,2500:9^,2900:9,3000:9^'
    reports=[]
    for name in ('baseline','adapted'):
      for chip in ('p25q80','uc25hq80'):
        states={}
        for label,script,ms in [('boot','',1600),('edit',keys,6500),('cold','',1800)]:
            vt.execute(name,chip,label,ms,script)
            states[label]=state(dest,name,chip,label)
        folder=dest/f'{name}-{chip}'
        boot=(folder/'boot.flash.bin').read_bytes();edit=(folder/'edit.flash.bin').read_bytes();cold=(folder/'cold.flash.bin').read_bytes()
        changed=[i for i in range(len(boot)) if boot[i]!=edit[i]]
        r=dict(name=name,chip=chip,oct_plus2=[states[x]['oct_plus2'] for x in ('boot','edit','cold')],
            gates=[states[x]['flash_ok'] for x in ('boot','edit','cold')],
            bank_magic=[states[x]['bank'][:8] for x in ('boot','edit','cold')],
            bank_ram_cold_equal=states['edit']['bank']==states['cold']['bank'],
            settings_ram_cold_equal=states['edit']['set']==states['cold']['set'],
            changed_sectors=[hex(i) for i in sorted({i//4096*4096 for i in changed})],
            writes_within_allowed=all(0x98000<=i<0x99000 or 0xfc000<=i<0xfd000 for i in changed),
            cold_flash_equal=edit==cold)
        print(json.dumps(r),flush=True);reports.append(r)
    (dest/'persistence-summary.json').write_text(json.dumps(reports,indent=2))
def admission(dest):
    results=[]
    for name in ('baseline','adapted'):
      for chip in ('p25q80','uc25hq80'):
        for mode,env in [('normal',{}),('recovery',{'FM1_BENCH_KEYS':'0:0,1000:0^'})]:
            r=vu.run(name,chip,'admission-'+mode,ms=3000,extra_env=env,verbose=False)
            st=state(dest,name,chip,'admission-'+mode)
            results.append(dict(name=name,chip=chip,mode=mode,flash_ok=st['flash_ok'],recovery_active=st['recovery_active'],requests=[{k:m[k] for k in ('request_addr','request_len')} for m in r['messages'] if 'request_addr'in m],changed_sectors=r['changed_sectors']))
            print(json.dumps(results[-1]),flush=True)
    (dest/'admission-summary.json').write_text(json.dumps(results,indent=2))
def staging(dest):
    # Discover one complete transcript, then replay unchanged against both builds/parts.
    cache=dest/'adapted-p25q80/staging-adapted.json'
    summary=json.loads(cache.read_text()) if cache.exists() else vu.stage('adapted','p25q80',target='adapted',max_rounds=40)
    schedule=[(t,bytes.fromhex(m)) for t,m in summary['final']['schedule']]
    (dest/'staging-transcript.json').write_text(json.dumps(summary['final']['schedule'],indent=2))
    from inspect_fwsc import codec
    results=[]
    ota=(OUT/'adapted/build/loader/ota.bin').read_bytes()
    for name in ('baseline','adapted'):
      for chip in ('p25q80','uc25hq80'):
        for mode,env in [('normal',{}),('recovery',{'FM1_BENCH_KEYS':'0:0,1000:0^'})]:
            r=vu.run(name,chip,'staging-'+mode,schedule=schedule,ms=schedule[-1][0]+550,extra_env=env,verbose=False)
            folder=dest/f'{name}-{chip}'; before=(folder/'boot.flash.bin').read_bytes();after=(folder/f'staging-{mode}.flash.bin').read_bytes()
            payload=after[0xe0020:0xe0020+len(ota)-32]==ota[32:]
            record=after[0xe4f00:0xe4f70]
            crc=int.from_bytes(record[:2],'little')==codec.crc16(record[2:80])
            changed=[i for i in range(len(after)) if before[i]!=after[i]]
            result=dict(name=name,chip=chip,mode=mode,payload_exact=payload,record_crc_ok=crc,changed_sectors=r['changed_sectors'],writes_within_staging=all(0xe0000<=i<0xe5000 for i in changed),requests=sum('request_addr'in m for m in r['messages']))
            results.append(result);print(json.dumps(result),flush=True)
    (dest/'staging-summary.json').write_text(json.dumps(results,indent=2))
def loader(dest):
    for variant in ('baseline','adapted'):
        vt.CASES['loader-'+variant]=(f'output/cs1-stage4/{variant}/build/loader-probe/TEST-ONLY.fwsc',None)
    image=vu.logical((OUT/'adapted/build/cs1.fwsc').read_bytes())
    schedule=[(1800,vu.HS),(2200,vu.START)]
    cache=dest/'loader-transcript.json'
    if cache.exists(): schedule=[(t,bytes.fromhex(m)) for t,m in json.loads(cache.read_text())]
    else:
      for i in range(6):
        r=vu.run('loader-adapted','p25q80',f'discover-{i}',schedule=schedule,ms=schedule[-1][0]+500,verbose=False)
        pending=[m for m in r['messages'] if 'request_addr'in m and m['ms']>=schedule[-1][0]]
        if not pending: raise RuntimeError('Loader stopped before bounded gate probe')
        req=pending[-1];addr,n=req['request_addr'],req['request_len'];print('loader request',hex(addr),n,flush=True)
        if addr==0x400: break # first read of package flash head, strictly AFTER ldr_flash_known
        assert addr+n<=len(image) and n<=512
        schedule.append((req['ms']+40,vu.response(addr,image[addr:addr+n],req['flags'])))
      else: raise RuntimeError('Loader did not reach post-admission read')
      cache.write_text(json.dumps([(t,m.hex()) for t,m in schedule],indent=2))
    results=[]
    for variant in ('baseline','adapted'):
      name='loader-'+variant
      for chip in ('p25q80','uc25hq80'):
        vu.run(name,chip,'boot',schedule=[],ms=1000,verbose=False)
        r=vu.run(name,chip,'gate',schedule=schedule,ms=schedule[-1][0]+500,verbose=False)
        folder=dest/f'{name}-{chip}';ram=(folder/'gate.ram.bin').read_bytes();code=(OUT/variant/'build/loader/loader.bin').read_bytes()
        before=(folder/'boot.flash.bin').read_bytes();after=(folder/'gate.flash.bin').read_bytes()
        req=[m['request_addr'] for m in r['messages'] if 'request_addr'in m]
        item=dict(variant=variant,chip=chip,unmodified_loader_in_ram=ram[0xa800:0xa800+len(code)]==code,requests=[hex(a) for a in req],passed_id_gate=0x400 in req,flash_unchanged=before==after)
        results.append(item);print(json.dumps(item),flush=True)
    (dest/'loader-summary.json').write_text(json.dumps(results,indent=2))
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['persistence','admission','staging','loader']);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    dest=a.destination.resolve();dest.mkdir(parents=True,exist_ok=True);configure(dest)
    globals()[a.mode](dest)
if __name__=='__main__':main()
