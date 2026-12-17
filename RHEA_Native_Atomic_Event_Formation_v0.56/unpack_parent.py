"""Verify and extract the unchanged parent research archive."""
import pathlib,hashlib,json,zipfile
p=pathlib.Path(__file__).resolve().parent
m=json.loads((p/'v56/selected_manifest_v56.json').read_text())
arc=p/'RHEA_Native_Recursive_Clause_Local_Event_Ownership_v0.55.zip'
assert hashlib.sha256(arc.read_bytes()).hexdigest()==m['parent_sha256']
dst=p/'v55';dst.mkdir(exist_ok=True)
with zipfile.ZipFile(arc) as z:
    for n in z.namelist():
        q=dst/n
        assert q.resolve().is_relative_to(dst.resolve()),n
        if q.exists():assert q.read_bytes()==z.read(n),f'conflicting parent file {n}'
        else:z.extract(n,dst)
for line in (dst/'SHA256SUMS.txt').read_text().splitlines():
    h,n=line.split('  ',1);assert hashlib.sha256((dst/n).read_bytes()).hexdigest()==h,n
print('Parent archive and members verified.')
