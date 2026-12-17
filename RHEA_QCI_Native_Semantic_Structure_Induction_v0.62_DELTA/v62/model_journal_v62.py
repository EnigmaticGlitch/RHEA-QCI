"""Native-encrypted, versioned model activation with explicit rollback.

This is an auditable local model lifecycle. It is not an external monotonic
counter and cannot defeat an attacker who replaces an entire valid old store.
"""
from pathlib import Path
import json,os
from typed_structure_v62 import canonical,digest,verify_model

class ModelJournal:
    def __init__(self,directory,crypto):
        self.path=Path(directory);self.path.mkdir(parents=True,exist_ok=True)
        self.crypto=crypto
    def install(self,model):
        verify_model(model);mid=model['model_id'];p=self.path/(mid+'.sealed')
        blob=self.crypto.seal(canonical(model),context='v62/model/'+mid,purpose='semantic-model')
        if p.exists():
            old=self.crypto.open(p.read_bytes(),context='v62/model/'+mid,purpose='semantic-model')
            if old!=canonical(model):raise ValueError('immutable model conflict')
            return mid
        fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(blob)
        return mid
    def model(self,mid):
        raw=self.crypto.open((self.path/(mid+'.sealed')).read_bytes(),context='v62/model/'+mid,purpose='semantic-model')
        result=json.loads(raw)
        if result['model_id']!=mid:raise ValueError('model identity conflict')
        verify_model(result);return result
    def history(self):
        rows=[];previous=None
        for seq,p in enumerate(sorted(self.path.glob('transition_*.sealed'))):
            if p.name!=f'transition_{seq:06d}.sealed':raise ValueError('journal gap')
            raw=self.crypto.open(p.read_bytes(),context=f'v62/model-journal/{seq}',purpose='semantic-control')
            row=json.loads(raw);core={k:v for k,v in row.items() if k!='digest'}
            if row['sequence']!=seq or row['previous']!=previous or row['digest']!=digest(core):raise ValueError('journal chain')
            self.model(row['model_id']);rows.append(row);previous=row['digest']
        return rows
    def activate(self,mid,reason,rollback=False):
        self.model(mid);rows=self.history()
        if rows and mid in {r['model_id'] for r in rows} and mid!=rows[-1]['model_id'] and not rollback:
            raise ValueError('explicit rollback required')
        row=dict(sequence=len(rows),model_id=mid,reason=reason,rollback=bool(rollback),previous=rows[-1]['digest'] if rows else None)
        row['digest']=digest(row)
        blob=self.crypto.seal(canonical(row),context=f'v62/model-journal/{len(rows)}',purpose='semantic-control')
        fd=os.open(self.path/f'transition_{len(rows):06d}.sealed',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(blob)
        return row
    def active(self,expected_id=None,expected_head=None):
        rows=self.history()
        if not rows:raise ValueError('no active model')
        last=rows[-1]
        if expected_id is not None and expected_id!=last['model_id']:raise ValueError('unexpected active model')
        if expected_head is not None and expected_head!=last['digest']:raise ValueError('unexpected journal head')
        return self.model(last['model_id'])
