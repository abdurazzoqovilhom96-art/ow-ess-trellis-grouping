"""Run this copy from 22_CHECKSUMS with python -I -B verify_tree.py."""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
tree=Path(__file__).resolve().parents[1]
file=tree/'22_CHECKSUMS/MANIFEST.json'
if not file.is_file():raise SystemExit('Run the verify_tree.py copy in a sealed result, not in audit.')
m=json.loads(file.read_bytes())
names={f.relative_to(tree).as_posix() for f in tree.rglob('*') if f.is_file() and f!=file}
if names!=set(m):raise SystemExit('Manifest member set differs from disk.')
for key,h in m.items():
    with (tree/key).open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!=h:raise SystemExit('Digest mismatch in '+key)
print('Content manifest matched',len(names),'files.')
source=tree/'15_REPRODUCIBILITY/OW_ESS_V9_1'
sys.path.insert(0,str(source))
from run import verify_result
verify_result(tree)
