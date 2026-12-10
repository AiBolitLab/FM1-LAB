"""Static CS-1 package evidence only: unwrap existing FWSC, decode ID comparisons.
No emulated CPU execution, patching, builds, downloads or physical I/O.
Requires the supplied fm1-emu.exe solely for its --list decoder mode.
"""
import json
import subprocess
import sys
from pathlib import Path
sys.dont_write_bytecode = True
from inspect_fwsc import ROOT, inspect
from pi32_lab import ISA, decode, operand

def main():
    report = inspect(ROOT/'upstream/CS-1/web/site/firmware/cs1.fwsc')
    out = ROOT/'output/legacy'
    out.mkdir(parents=True, exist_ok=True)
    classes = [e for e in ISA if e['name'] in ('r_mov_i', 'r_mov_h', 'r_mov_i_l4', 'r_mov_h_l4')]
    results = []
    for member, base in [('xip.bin', 0x02000000), ('updater.ram.bin', 0x01c0a800)]:
        path = ROOT/'output/unpacked/cs1'/member
        data = path.read_bytes()
        hits = []
        for off in range(0, len(data)-5, 2):
            word = int.from_bytes(data[off:off+6], 'little')
            for entry in classes:
                if word & entry['mask'] != entry['match'] or len(entry['slots']) != 2:
                    continue
                value = operand(entry['slots'][1], word)
                if value not in (0x856014, 0xb36014):
                    continue
                decoded = decode(data, off, base)
                if value in decoded['ops']:
                    hits.append(dict(offset=off, address=hex(base+off), value=hex(value)))
                break
        for hit in hits:
            # --list fixes input base at XIP_BASE; RAM listing below is explicitly rebased.
            # Narrow CS-1 contexts begin at the validated call / stack-load boundary.
            before = 4 if member == 'updater.ram.bin' else 10
            start = 0x02000000 + max(0, hit['offset']-before)
            end = 0x02000000 + hit['offset']+40
            native = subprocess.check_output([str(ROOT/'tools/emulator/fm1-emu.exe'),
                                              '--list', str(path), hex(start), hex(end)],
                                             encoding='utf-8', errors='replace')
            name = member.replace('.', '_')+'-'+hit['address']+'.txt'
            note = f"Member {member}; actual base {base:#x}; listing base 0x02000000. Static decode, not execution.\n"
            (out/name).write_text(note+native, encoding='utf-8')
            hit['native_listing'] = name
        results.append(dict(member=member, base=hex(base), candidates=hits))
    evidence = dict(package_sha256=report['sha256'], identity=report['identity'],
                    app_crc_ok=report['app_crc_ok'], app=report['app'], scans=results,
                    limitation='Halfword candidate scan plus local linear decoding; no complete CFG or CPU test.')
    (out/'cs1-gates.json').write_text(json.dumps(evidence, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
