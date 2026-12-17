"""Bounded native RCM segmented checkpoint + trusted anchor CAS interface.
FileAnchor is a local test implementation, NOT an independent tamper-resistant service.
"""
import hashlib,json,os,secrets,tempfile,fcntl
from pathlib import Path
from memory_substrate import pack,unpack,capture_runtime
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def valid_digest(s):return type(s) is str and len(s)==64 and all(c in "0123456789abcdef" for c in s)
def validate_anchor(a):
    if type(a) is not dict or set(a)!={"revision","digest"} or type(a["revision"]) is not int or a["revision"]<0 or not valid_digest(a["digest"]):raise ValueError("anchor")
def durable_replace(path,data,hook=lambda _:None):
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".pending-")
    try:
        with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        hook("temp_synced")
        os.replace(tmp,path)
        hook("renamed")
        dfd=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(dfd)
        finally:os.close(dfd)
        hook("dir_synced")
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

class FileAnchor:
    """Trusted test-side file anchor, serialized by OS lock; no rollback protection
    when the anchor directory itself is compromised or reverted.
    """
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        self.path=self.root/"anchor.json";self.lock=self.root/"anchor.lock"
    def read(self):
        try:a=json.loads(self.path.read_bytes())
        except FileNotFoundError:return None
        validate_anchor(a);return a
    def cas(self,expected,new,hook=lambda _:None):
        validate_anchor(new)
        if expected is not None:validate_anchor(expected)
        if new["revision"]!=(0 if expected is None else expected["revision"]+1):raise ValueError("revision")
        with open(self.lock,"a+b") as f:
            fcntl.flock(f,fcntl.LOCK_EX)
            if self.read()!=expected:return False
            durable_replace(self.path,canonical(new),lambda stage:hook("anchor_"+stage))
            return True

class SegmentedStore:
    def __init__(self,root,master,anchor,*,chunk_size=256*1024,max_total=64*1024*1024,max_chunks=256):
        if type(master) is not bytes or len(master)!=32:raise ValueError("external key")
        if not 1<=chunk_size<=RHEACryptoMethod.MAX_PAYLOAD or not 1<=max_chunks<=1024 or not 1<=max_total<=64*1024*1024:raise ValueError("limits")
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        self.master=master;self.anchor=anchor
        self.maintenance_lock=self.root/"maintenance.lock"
        self.chunk_size=chunk_size;self.max_total=max_total;self.max_chunks=max_chunks
    def _authority(self):
        c=RHEACryptoMethod();c._root=self.master;return c
    def _put(self,data,suffix):
        h=digest(data);p=self.root/(h+suffix)
        if p.exists():
            if p.read_bytes()!=data:raise ValueError("content collision")
        else:durable_replace(p,data)
        return h
    def _get(self,h,suffix,limit):
        if not valid_digest(h):raise ValueError("object digest")
        p=self.root/(h+suffix)
        if p.stat().st_size>limit:raise ValueError("object too large")
        data=p.read_bytes()
        if digest(data)!=h:raise ValueError("object integrity")
        return data
    def _context(self,header,kind,index=None):
        return canonical(dict(header=header,kind=kind,index=index)).decode()
    def _stage(self,state,expected,hook=lambda _:None):
        if expected is not None:validate_anchor(expected)
        raw=canonical(pack(state))
        if len(raw)>self.max_total:raise ValueError("checkpoint total size")
        count=(len(raw)+self.chunk_size-1)//self.chunk_size
        if not 1<=count<=self.max_chunks:raise ValueError("checkpoint chunk count")
        header=dict(version=28,revision=0 if expected is None else expected["revision"]+1,
                    previous=None if expected is None else expected["digest"],salt=secrets.token_hex(32))
        chunks=[]
        c=self._authority()
        try:
            for i in range(count):
                payload=raw[i*self.chunk_size:(i+1)*self.chunk_size]
                record=c.seal(payload,context=self._context(header,"chunk",i),purpose="pmr-segment-v28")
                chunks.append(dict(index=i,digest=self._put(record,".chunk"),size=len(payload)))
                hook("chunk_"+str(i))
            manifest=canonical(dict(header=header,total=len(raw),chunks=chunks))
            sealed=c.seal(manifest,context=self._context(header,"manifest"),purpose="pmr-manifest-v28")
        finally:c.close()
        blob=canonical(dict(header=header,record=sealed.hex()))
        manifest_id=self._put(blob,".manifest")
        hook("manifest_durable")
        return dict(revision=header["revision"],digest=manifest_id)
    def commit(self,p,expected,hook=lambda _:None):
        with open(self.maintenance_lock,"a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            if self.anchor.read()!=expected:raise RuntimeError("stale expected anchor")
            if expected is not None:self.load(expected)
            candidate=self._stage(capture_runtime(p),expected,hook)
            hook("before_cas")
            if not self.anchor.cas(expected,candidate,hook):raise RuntimeError("CAS conflict")
            hook("after_cas")
            return candidate

    def prune_orphans(self):
        """Exclusive maintenance: retain the entire authenticated committed chain.
        Assumes all writers use this store's maintenance lock and trusted anchor.
        """
        with open(self.maintenance_lock,"a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            active=self.anchor.read()
            if active is None:raise ValueError("no trusted committed chain")
            keep=set();a=active
            while a is not None:
                m=self.manifest(a)
                # Authenticate full contents before deleting anything.
                self.load(a)
                keep.add(a["digest"]+".manifest")
                keep.update(x["digest"]+".chunk" for x in m["chunks"])
                h=m["header"];prev=h["previous"]
                if a["revision"]==0:
                    if prev is not None:raise ValueError("invalid genesis")
                    a=None
                else:
                    if not valid_digest(prev):raise ValueError("missing predecessor")
                    a=dict(revision=a["revision"]-1,digest=prev)
            if self.anchor.read()!=active:raise RuntimeError("anchor changed")
            removed=[]
            for file in self.root.iterdir():
                if file.name not in keep and ((file.suffix in (".chunk",".manifest") and valid_digest(file.stem)) or file.name.startswith(".pending-")):
                    file.unlink();removed.append(file.name)
            dfd=os.open(self.root,os.O_RDONLY)
            try:os.fsync(dfd)
            finally:os.close(dfd)
            return dict(retained=len(keep),removed=len(removed))
    def manifest(self,a):
        validate_anchor(a)
        blob=self._get(a["digest"],".manifest",2*(RHEACryptoMethod.MAX_PAYLOAD+40)+4096)
        x=json.loads(blob);h=x["header"]
        if h["version"]!=28 or h["revision"]!=a["revision"]:raise ValueError("header")
        c=self._authority()
        try:m=json.loads(c.open(bytes.fromhex(x["record"]),context=self._context(h,"manifest"),purpose="pmr-manifest-v28"))
        finally:c.close()
        if m["header"]!=h or type(m["total"]) is not int or not 1<=m["total"]<=self.max_total:raise ValueError("manifest bound")
        chunks=m["chunks"]
        if not 1<=len(chunks)<=self.max_chunks or any(type(x["size"]) is not int or not 1<=x["size"]<=RHEACryptoMethod.MAX_PAYLOAD or x["index"]!=i or not valid_digest(x["digest"]) for i,x in enumerate(chunks)):raise ValueError("chunk manifest")
        if sum(x["size"] for x in chunks)!=m["total"]:raise ValueError("manifest length")
        return m
    def load(self,a=None):
        # Default is trust anchor; supplying an explicit historical anchor is
        # intentionally an archival operation, not active recovery.
        if a is None:a=self.anchor.read()
        if a is None:raise FileNotFoundError("no committed checkpoint")
        m=self.manifest(a);out=bytearray();c=self._authority()
        try:
            # Native open rejects unknown epoch. Chunk count cap and total cap
            # ensure one native record epoch (native max bytes 1 GiB).
            for x in m["chunks"]:
                record=self._get(x["digest"],".chunk",x["size"]+40)
                data=c.open(record,context=self._context(m["header"],"chunk",x["index"]),purpose="pmr-segment-v28")
                if len(data)!=x["size"]:raise ValueError("chunk length")
                out.extend(data)
        finally:c.close()
        if len(out)!=m["total"]:raise ValueError("checkpoint total")
        return unpack(json.loads(out))
