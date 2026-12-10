"""Execute only the decoded straight-line JEDEC predicates, not a CPU emulator.
Fixtures: r0 is the returned JEDEC value; stop at byte-store to flash_ok.
Reject unrecognized instruction classes. No firmware changes.
"""
import json
from pi32_lab import ROOT,decode,line
CASES={'felucca-1.7.0':0x31dfe,'felucca-1.8.2':0x32898,'felucca-1.8.4':0x32be6}
def evaluate(data,start,jedec):
    regs=[0]*16; regs[0]=jedec; off=start; steps=[]
    while True:
        d=decode(data,off,0x2000120); steps.append(line(d)); off+=d['length']; n=d['name']; op=d['ops']
        if n.startswith('r_mov_i') and d['syntax']=='R = #i': regs[op[0]]=op[1]
        elif n=='if_r_ne_r':
            if regs[op[0]]==regs[op[1]]: off+=decode(data,off)['length']
        elif n=='r_mov_r_r' and d['syntax']=='R = R | R': regs[op[0]]=regs[op[1]]|regs[op[2]]
        elif n=='b_r_i_mov_r_l4': return dict(result=regs[op[2]]&255,address=hex(regs[op[0]]+op[1]),steps=steps)
        else: raise ValueError(f'Unsupported instruction: {line(d)}')
        if len(steps)>20: raise ValueError('predicate did not stop')
if __name__=='__main__':
    out={}
    for version,start in CASES.items():
        data=(ROOT/'output/unpacked'/version/'app.trim.bin').read_bytes()
        results={hex(j):evaluate(data,start,j) for j in (0x856014,0xb36014,0xeb6014,0,0xffffff)}
        for j,r in results.items():
            expected=int(int(j,16)==0x856014 or (version!='felucca-1.7.0' and int(j,16)==0xb36014))
            assert r['result']==expected,(version,j,r)
        out[version]=results
        print(version,[(j,r['result'],r['address']) for j,r in results.items()])
    (ROOT/'output/analysis/felucca-predicate.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
