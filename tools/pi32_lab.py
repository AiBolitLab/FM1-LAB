"""Local pi32v2 instruction inspection, based on fm1-emu generated decoder tables.
Not an authoritative vendor disassembler. Outputs explicit class and operands.
No execution, assembly, patching or device access.
"""
import re, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load():
    text=(ROOT/'upstream/fm1-emu/crates/fm1-isa/src/generated_isa.rs').read_text(encoding='utf-8')
    entries=[]
    for block in text.split('    IsaEntry {')[1:]:
        def field(n): return re.search(r'\b'+n+r': (.*?),\n',block)[1]
        e={k:int(field(k)) for k in ('len','count')}
        e.update({k:json.loads(field(k)) for k in ('name','syntax')})
        e['mask']=int(field('mask').split('_')[0],16); e['match']=int(field('match_').split('_')[0],16)
        samples=block.split('samples: &[',1)[1].split(']',1)[0]
        e['samples']={int(s,16) for s in re.findall(r'0x([0-9a-f]+)_u64',samples)}
        slots=[]
        for s in re.findall(r'SlotSpec \{ (.*?) \}',block):
            kind=re.search(r'SlotKind::(\w+)',s)[1]
            pieces=[tuple(map(int,p)) for p in re.findall(r'\((\d+), (\d+)\)',s)]
            slots.append(dict(kind=kind,pieces=pieces,**{k:int(re.search(k+r': (-?\d+)',s)[1]) for k in ('mult','adj','hi','lo')}))
        e['slots']=slots; entries.append(e)
    return entries
ISA=load()
def operand(s,raw):
    c=bits=0
    for lo,hi in s['pieces']:
        n=hi-lo+1; c|=((raw>>lo)&((1<<n)-1))<<bits; bits+=n
    k=s['kind']; signed=c-(1<<bits) if bits and c>>(bits-1) else c
    if k=='Rel': return signed*s['mult']
    if k=='Adj': return c-s['adj']
    if k=='Scaled': return c*s['mult']-s['adj']
    if k=='Const': return s['adj']
    if k=='Zero32': return c or 32
    if k in ('Bit','NBit'): return (1<<(c&31)) if k=='Bit' else (~(1<<(c&31)))&0xffffffff
    if k in ('Composed','NComposed'):
        code=(raw>>24)&15; m=(raw>>16)&255
        v=[m,m*0x10001,(m<<8)*0x10001,m*0x1010101][code] if code<4 else (0x80|(m&127))<<(32-((code<<1)|(m>>7)))
        return v if k=='Composed' else (~v)&0xffffffff
    return c
def decode(data,off,base=0):
    w=int.from_bytes(data[off:off+6],'little'); best=None
    for e in ISA:
        if w&e['mask']!=e['match']: continue
        if e['name']=='r_mov_i_l2' and not (w&0xe0c0==0x2040 or w&0xfff8==0x14c0): continue
        if best is None: best=e
        if w&((1<<(e['len']*8))-1) in e['samples']: best=e; break
    if best is None: return dict(offset=off,address=base+off,length=2,bytes=data[off:off+2].hex(),syntax='UNKNOWN',ops=[],name='unknown')
    ops=[operand(s,w) for s in best['slots']]
    # generated table stores a constant zero for this family; core interpreter
    # and older derived operand table implement the actual short immediate.
    if best['name']=='r_mov_i_l2':
        ops=[w&7, ((w>>8)&31)|((w>>3)&7)<<5] if w&0xe0c0==0x2040 else [8+(w&7),0]
    if best['name'] in ('if_r_ne_r','if_r_eq_r'):
        ops=[(w>>20)&15,(w>>24)&15]
    return dict(offset=off,address=base+off,length=best['len'],bytes=data[off:off+best['len']].hex(),syntax=best['syntax'],ops=ops,name=best['name'])
def listing(data,start,end,base=0):
    off=start
    while off<min(end,len(data)):
        d=decode(data,off,base); yield d; off+=d['length']
def line(d):
    return f"{d['address']:08x} +{d['offset']:06x} {d['bytes']:<12} {d['syntax']} {d['ops']} [{d['name']}]"
if __name__=='__main__':
    data=Path(sys.argv[1]).read_bytes(); start=int(sys.argv[2],0); end=int(sys.argv[3],0); base=int(sys.argv[4],0) if len(sys.argv)>4 else 0
    for d in listing(data,start,end,base): print(line(d))
