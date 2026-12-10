"""Recreate source excerpts, focused instruction listings and integrity evidence offline."""
import sys
sys.dont_write_bytecode=True
import csv,json,hashlib,tarfile,subprocess
from pathlib import Path
from pi32_lab import ROOT,listing,line
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    out=ROOT/'output/analysis'; out.mkdir(parents=True,exist_ok=True)
    excerpts=ROOT/'output/source-excerpts'; excerpts.mkdir(parents=True,exist_ok=True)
    source=[]
    wanted={'project.c','fm1_flash.h','ldr_core.c','app.ld','crt0.S','loader.c'}
    for path in sorted((ROOT/'firmware').glob('*source.tar.gz')):
        with tarfile.open(path) as t:
            for m in t.getmembers():
                if m.isfile() and Path(m.name).name in wanted:
                    b=t.extractfile(m).read(); dest=excerpts/(path.name.replace('-source.tar.gz','')+'__'+m.name.replace('/','_'))
                    dest.write_bytes(b); source.append(dict(archive=path.name,member=m.name,sha256=sha(b),output=str(dest.relative_to(ROOT))))
    integrity=[]
    for row in csv.DictReader((ROOT/'evidence/input-hashes.csv').open(encoding='utf-8-sig')):
        p=ROOT/'firmware'/Path(row['File']).name; b=p.read_bytes()
        integrity.append(dict(file=p.name,size=len(b),sha256=sha(b),matches_inventory=sha(b).upper()==row['SHA256'].upper() and len(b)==int(row['Bytes'])))
    assert len(integrity)==13 and all(x['matches_inventory'] for x in integrity)
    repos={p.name:subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip() for p in (ROOT/'upstream').iterdir() if (p/'.git').exists()}
    windows=[('felucca-1.7.0','app.trim.bin',0x31dec,0x31e22,0x2000120),('felucca-1.8.2','app.trim.bin',0x32886,0x328ce,0x2000120),('felucca-1.8.4','app.trim.bin',0x32bd4,0x32c1c,0x2000120),('FM-1+VA-102','app.trim.bin',0x84440,0x844c4,0x2000120),('FM-1+VA-102','app.trim.bin',0x2a9f2,0x2aa18,0x2000120),('FM-1+VA-102','app.trim.bin',0x38c2,0x38da,0x2000120),('FM-1 (1)','app.trim.bin',0x7ecc4,0x7ed1c,0x2000140),('FM-1+VA-102','uboot.ram.bin',0xf14,0xf62,0x1c02000),('FM-1+VA-102','updater.ram.bin',0x5132,0x5192,0x1c0a800)]
    for version,name,start,end,base in windows:
        b=(ROOT/'output/unpacked'/version/name).read_bytes()
        dest=out/(version+'.'+name+'.'+hex(start)+'.txt'); dest.write_text('\n'.join(line(d) for d in listing(b,start,end,base))+'\n',encoding='utf-8')
    a=(ROOT/'output/unpacked/FM-1_015/app.trim.bin').read_bytes(); b=(ROOT/'output/unpacked/FM-1+VA-102/app.trim.bin').read_bytes()
    shared={f'{lo:#x}..{hi:#x}':dict(equal=a[lo:hi]==b[lo:hi],sha256=sha(a[lo:hi]),bytes=hi-lo) for lo,hi in ((0x84440,0x844c4),(0x83f40,0x847d4))}
    evidence=dict(repositories=repos,originals=integrity,source_excerpts=source,v15_baud_shared_regions=shared)
    (out/'evidence.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
    print('Original integrity:',len(integrity),'of 13 match inventory. Source excerpts:',len(source),'; focused listings:',len(windows));print('V15/Baud shared:',shared)
if __name__=='__main__': main()
