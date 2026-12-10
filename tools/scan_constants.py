"""Decode immediate-bearing instructions on halfword candidates; save hits and context.
Candidate hits are NOT proven instruction boundaries/reachable functions.
"""
import json
from pathlib import Path
from pi32_lab import ROOT, ISA, decode, listing, line, operand
TARGETS={0x856014,0xb36014,0x8560,0xb360,0x6014,0x11c00,0x11c08,0x9f}
CLASSES=[e for e in ISA if e['name'] in ('r_mov_i','r_mov_h','r_mov_i_l4','r_mov_h_l4') or (e['syntax'].startswith('R = #') and len(e['slots'])==2)]
def run():
    out=ROOT/'output/analysis'; out.mkdir(parents=True,exist_ok=True)
    allhits={}
    for path in sorted((ROOT/'output/unpacked').glob('*/app.trim.bin')):
        data=path.read_bytes(); hits=[]; contexts=[]
        base=int(json.loads((path.parent/'manifest.json').read_text())['app']['xip_address'],16)
        for off in range(0,len(data)-5,2):
            w=int.from_bytes(data[off:off+6],'little')
            for e in CLASSES:
                if w&e['mask']!=e['match'] or len(e['slots'])!=2: continue
                value=(((w>>8)&31)|((w>>3)&7)<<5) if e['name']=='r_mov_i_l2' and w&0xe0c0==0x2040 else operand(e['slots'][1],w)
                if value not in TARGETS: continue
                d=decode(data,off,base)
                if value not in d['ops']: continue
                hits.append(d)
                contexts.append('\nCANDIDATE '+hex(value)+'\n'+'\n'.join(line(x) for x in listing(data,max(0,off-32),off+64,base)))
                break
        allhits[path.parent.name]=hits
        (out/(path.parent.name+'.constants.txt')).write_text('\n'.join(contexts),encoding='utf-8')
        print(path.parent.name,[(hex(d['offset']),[hex(x) for x in d['ops']]) for d in hits if any(x in (0x856014,0xb36014,0x8560,0xb360,0x6014) for x in d['ops'])])
    (out/'constant_hits.json').write_text(json.dumps(allhits,indent=2),encoding='utf-8')
if __name__=='__main__': run()
