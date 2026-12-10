"""Fresh reproducible suite, never reuse or overwrite earlier experiment state.
python tools/reproduce_virtual_suite.py --destination output/replay-001 [--staging]
"""
import argparse,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--destination',required=True);p.add_argument('--staging',action='store_true');a=p.parse_args()
dest=Path(a.destination).resolve();root=Path(__file__).resolve().parents[1]
if root/'output' not in dest.parents:raise SystemExit('Destination must be below lab output/')
if dest.exists():raise SystemExit('Choose a fresh destination; previous evidence is preserved')
dest.mkdir(parents=True);os.environ['FM1LAB_RESULTS_DIR']=str(dest)
from virtual_tests import execute
from virtual_usb import run,stage
chips=('p25q80','uc25hq80')
color='1800:HOME,2800:HOME^,3000:e2:+1,3400:HOME,3550:HOME^'
preset='2000:e6:+1,2300:SAVE,2450:SAVE^,2900:SAVE,3050:SAVE^'
for name in ('felucca170','felucca182','felucca184','stock15','stock16','baud102','mod165','mod166','beetle183'):
 for chip in chips:
  execute(name,chip,'boot',1800)
  if name.startswith('felucca'):
   execute(name,chip,'color-save',5000,color);execute(name,chip,'reboot',1800)
  elif name in ('stock15','stock16','baud102'):
   execute(name,chip,'save-probe',6000,preset);execute(name,chip,'reboot',6000)
  elif name in ('mod165','mod166'):
   execute(name,chip,'save-probe',5000,'2000:SAVE,2150:SAVE^,2600:SAVE,2750:SAVE^');execute(name,chip,'reboot',3000)
  if name in ('felucca170','felucca182','stock15','stock16','baud102'):
   run(name,chip)
   if a.staging:stage(name,chip)
from summarize_virtual import main as summarize
summarize()
print('Suite complete:',dest)
