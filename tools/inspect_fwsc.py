"""Offline, read-only inputs; extract derived images with CRC evidence. Python stdlib only.
Uses local Felucca codec and m-bootloader FWSC reader; never imports their CLIs.
Run from lab root: python tools/inspect_fwsc.py
"""
import sys, json, hashlib, struct, importlib.util
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
sys.path.insert(0, str(ROOT/'upstream/m-bootloader/tools'))
fw = module('fwsc_local', ROOT/'upstream/m-bootloader/tools/fwsc.py')
codec = module('felucca_codec', ROOT/'upstream/Felucca/tools/fm1pkg_make.py')
def sha(b): return hashlib.sha256(b).hexdigest()
def u16(b, o=0): return struct.unpack_from('<H', b, o)[0]
def head(b, at):
    h=b[at:at+32]
    return dict(name=h[16:].split(b'\0')[0].decode('ascii','replace'), offset=struct.unpack_from('<I',h,4)[0], size=struct.unpack_from('<I',h,8)[0], flags=h[12], last=u16(h,14), header_crc_ok=codec.crc16(h[2:])==u16(h), data_crc=u16(h,2))
def directory(b, start, masked=False):
    rows=[]
    for at in range(start, min(len(b),start+4096),32):
        if masked: codec.enc(b,at,32)
        h=head(b,at); rows.append(h)
        if h['last']: return rows
    raise ValueError('unterminated directory')
def inspect(path):
    raw=path.read_bytes(); identity,prefix,image=fw.unweave(raw); entries=fw.entries(image)
    out=ROOT/'output/unpacked'/path.stem; out.mkdir(parents=True,exist_ok=True)
    report=dict(file=path.name, sha256=sha(raw), identity=identity, prefix_blocks=prefix, header_list_size_ok=True, entries=entries)
    for e in entries:
        data=image[e['offset']:e['offset']+e['size']]
        e['crc_ok']=codec.crc16(data)==e['crc']; e['sha256']=sha(data)
        (out/Path(e['name']).name).write_bytes(data)
        if e['type']==100:
            try:
                code=fw.updater_code(data); (out/'updater.ram.bin').write_bytes(code)
                report['updater']=dict(load='0x01c0a800',size=len(code),sha256=sha(code),crc_ok=True)
            except Exception as ex: report['updater_error']=str(ex)
    e=next(e for e in entries if e['type']==0)
    flash=bytearray(image[e['offset']:e['offset']+e['size']]); top=directory(flash,32,True)
    codec.enc(flash,0,32); report['flash_header_crc_ok']=codec.crc16(flash[2:32])==u16(flash)
    report['top']=top
    spl=next(h for h in top if h['name']=='uboot.boot')
    stored=bytes(flash[spl['offset']:spl['offset']+spl['size']])
    (out/'uboot.stored.bin').write_bytes(stored)
    report['spl']=dict(stored_sha256=sha(stored),decoded=False)
    for encoding,plain in [('enc-ffff-separate-header-payload',fw.enc(stored[:16])+fw.enc(stored[16:])),('plain',stored)]:
        banks,length,load,offset,pcrc,hcrc=struct.unpack_from('<HHIIHH',plain)
        if codec.crc16(plain[:14])==hcrc and offset+length<=len(plain) and codec.crc16(plain[offset:offset+length])==pcrc:
            report['spl'].update(decoded=True,encoding=encoding,banks=banks,length=length,load=hex(load),offset=offset,header_crc_ok=True,payload_crc_ok=True)
            (out/'uboot.ram.bin').write_bytes(plain[offset:offset+length]); break
    isd=next(h for h in top if h['name']=='isd_config.ini'); at=isd['offset']
    report['chip_blob_crc_ok']=codec.crc16(flash[at:at+32])==u16(flash,at+32)
    key=codec.chipkey_decode(flash[at:at+32]); report['key']=hex(key)
    area=next(h['offset'] for h in top if h['name']=='app_dir_head')
    # Decode the entire available XIP window, including directories beyond app_area_head.
    xip=bytearray(flash[area:]); codec.sfc(xip,0,len(xip),0,key)
    (out/'xip.bin').write_bytes(xip)
    report['area_flash_offset']=hex(area); report['area_head']=head(xip,0)
    appdir=directory(xip,32); report['appdir']=appdir
    app=next(h for h in appdir if h['name']=='app.bin')
    data=bytes(xip[app['offset']:app['offset']+app['size']]); report['app_crc_ok']=codec.crc16(data)==app['data_crc']
    appbytes=data.rstrip(b'\xff'); (out/'app.trim.bin').write_bytes(appbytes)
    report['app']=dict(size=len(data),trimmed_size=len(appbytes),sha256=sha(appbytes),xip_address=hex(0x2000000+app['offset']),flash_offset=hex(area+app['offset']))
    counterpart=ROOT/'firmware'/(path.stem+'-app.bin')
    if counterpart.exists(): report['app']['matches_supplied_app']=appbytes==counterpart.read_bytes()
    # Directory immediately following the first area (e.g. V16 EXT_RESERVED).
    tail=report['area_head']['size']
    report['next_area_head']=head(xip,tail) if tail+32<=len(xip) else None
    (out/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
if __name__=='__main__':
    reports=[inspect(p) for p in sorted((ROOT/'firmware').glob('*.fwsc'))]
    (ROOT/'output/unpacked/summary.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
    for r in reports:
        print(r['file'],r['identity'],'app',r['app']['trimmed_size'],'CRC',r['app_crc_ok'],'members',[(e['name'],e['crc_ok']) for e in r['entries']], 'updater',r.get('updater',r.get('updater_error')))
