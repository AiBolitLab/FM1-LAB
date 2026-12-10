"""Prepare immutable-commit CS-1 copies and reuse pinned SDK blobs locally. No devices."""
import hashlib, io, json, subprocess, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/cs1-stage4'
COMMIT = '5dce8fadd3aa86cf47a3290289ee1c10b7c102e4'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    repo = ROOT / 'upstream/CS-1'
    assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip() == COMMIT
    archive = subprocess.check_output(['git','-C',str(repo),'archive','--format=zip',COMMIT])
    for name in ('baseline','adapted'):
        dest = OUT / name
        if dest.exists(): raise SystemExit(f'Refusing existing source copy: {dest}')
        zipfile.ZipFile(io.BytesIO(archive)).extractall(dest)
    # All three blobs already exist inside the published package. Do not fetch them again.
    unpacked = ROOT / 'output/unpacked/cs1'
    manifest = json.loads((unpacked/'manifest.json').read_text())
    xip = (unpacked/'xip.bin').read_bytes()
    cfg = next(e for e in manifest['appdir'] if e['name']=='cfg_tool.bin')
    import sys
    sys.path.insert(0,str(ROOT/'tools'))
    from inspect_fwsc import head, codec
    at = manifest['area_head']['size']
    eq = head(xip,at+32)
    blobs = {'uboot.boot':(unpacked/'uboot.stored.bin').read_bytes(),
             'cfg_tool.bin':xip[cfg['offset']:cfg['offset']+cfg['size']],
             'cfg/eq_cfg_hw.bin':xip[at+eq['offset']:at+eq['offset']+eq['size']]}
    assert codec.crc16(blobs['cfg/eq_cfg_hw.bin']) == eq['data_crc']
    import importlib.util
    spec=importlib.util.spec_from_file_location('cs1build',OUT/'baseline/tools/build.py')
    mod=importlib.util.module_from_spec(spec); sys.path.insert(0,str(OUT/'baseline/tools'));spec.loader.exec_module(mod)
    for rel,blob in blobs.items():
        assert sha(blob)==mod.SDK_SHA256[rel],rel
        p=OUT/'deps/sdk/cpu/wl82/tools'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(blob)
    adapted=OUT/'adapted'
    p=adapted/'firmware/hal/fm1_flash.h'
    text=p.read_text(); text=text.replace('#define RAMFN', '/* Known 1 MiB FM-1 parts; unknown IDs remain read-only. */\nstatic inline int fl_jedec_known(uint32_t id)\n{\n    return id == 0x856014u || id == 0xB36014u;\n}\n\n#define RAMFN',1);p.write_text(text)
    for rel in ('firmware/src/platform.c','firmware/src/recovery.c','firmware/loader/loader.c'):
        p=adapted/rel;t=p.read_text()
        old='fl_jedec_ram() == 0x856014u' if 'loader/' in rel else 'FL_FAR(fl_jedec_ram)() == 0x856014u'
        call='fl_jedec_ram()' if 'loader/' in rel else 'FL_FAR(fl_jedec_ram)()'
        assert t.count(old)==1,rel
        p.write_text(t.replace(old,'fl_jedec_known('+call+')'))
    (OUT/'provenance.json').write_text(json.dumps({'commit':COMMIT,'source_archive_sha256':sha(archive),'sdk_source':'existing published CS-1 FWSC, matching all build.py SDK_SHA256','sdk':{r:sha(b) for r,b in blobs.items()}},indent=2))
    print('Prepared baseline/adapted and verified all three SDK blobs')
if __name__=='__main__': main()
