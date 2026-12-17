"""RHEA-QCI v0.65: encrypted, append-only epistemic event workspace.

No legacy model or authority rule is changed. A persisted lexical binding is a
claim about evidence, never permission to emit a factual answer.
"""
from __future__ import annotations
from pathlib import Path
import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

ZERO = '0' * 64
MAX_EVENTS = 2048
MAX_EVENT_BYTES = 16384
SCHEMA = 1

class IntegrityError(RuntimeError):
    pass


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def sha_text(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

class EpistemicWorkspace:
    """Encrypted SQLite event ledger, locally verified on each opening.

    A separate 32-byte secret is required. The DB retains no plaintext source,
    mapping, question, or answer; metadata (event count) is visible. A truncated
    entire tail requires an external head anchor for detection, not supplied.
    """
    def __init__(self, path, master_key: bytes, scope: str):
        if not isinstance(master_key, bytes) or len(master_key) != 32:
            raise ValueError('A separate 32-byte workspace master key is required')
        if not isinstance(scope, str) or not 1 <= len(scope) <= 128:
            raise ValueError('Invalid scope')
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        self.path = p
        self.scope = scope
        self.conn = sqlite3.connect(str(p), timeout=30, isolation_level=None)
        self.conn.execute('PRAGMA journal_mode=DELETE')
        self.conn.execute('PRAGMA secure_delete=ON')
        self.conn.execute('PRAGMA synchronous=FULL')
        self.conn.execute('CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT NOT NULL)')
        self.conn.execute('CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY, previous TEXT NOT NULL, nonce BLOB NOT NULL, ciphertext BLOB NOT NULL, chain_hash TEXT NOT NULL)')
        rows = dict(self.conn.execute('SELECT k,v FROM meta').fetchall())
        if not rows:
            rows = {'schema':str(SCHEMA), 'scope_digest':sha_text(scope), 'instance':secrets.token_hex(16), 'salt':secrets.token_hex(16)}
            self.conn.execute('BEGIN IMMEDIATE')
            try:
                for k,v in rows.items():self.conn.execute('INSERT INTO meta(k,v) VALUES(?,?)', (k,v))
                self.conn.execute('COMMIT')
            except Exception:
                self.conn.execute('ROLLBACK');raise
        if rows.get('schema') != str(SCHEMA) or rows.get('scope_digest') != sha_text(scope):
            raise IntegrityError('Workspace schema/scope mismatch')
        self.instance = rows['instance']
        self.key = HKDF(algorithm=hashes.SHA256(),length=32,salt=bytes.fromhex(rows['salt']),
                        info=b'RHEA-QCI-v65-epistemic-ledger-v1').derive(master_key)
        self.aead = AESGCM(self.key)
        self._events = []
        self._head = ZERO
        self.verify()
        if os.name == 'posix':os.chmod(p,0o600)

    def _aad(self, seq, previous):
        return canonical(['rhea-qci', 'v65', self.instance, self.scope, seq, previous])

    def _chain(self, seq, previous, nonce, ciphertext):
        return hashlib.sha256(self._aad(seq,previous) + nonce + ciphertext).hexdigest()

    def verify(self):
        events=[];prior=ZERO
        rows=self.conn.execute('SELECT seq,previous,nonce,ciphertext,chain_hash FROM events ORDER BY seq').fetchall()
        if len(rows)>MAX_EVENTS:raise IntegrityError('Event capacity exceeded')
        for idx,(seq,prev,nonce,ct,head) in enumerate(rows,1):
            if seq!=idx or prev!=prior or not hmac.compare_digest(head,self._chain(seq,prev,nonce,ct)):
                raise IntegrityError('Event chain/sequence mismatch')
            try: data=self.aead.decrypt(nonce,ct,self._aad(seq,prev))
            except Exception as ex:raise IntegrityError('Workspace authentication failure') from ex
            if len(data)>MAX_EVENT_BYTES:raise IntegrityError('Oversized event')
            try:ev=json.loads(data)
            except Exception as ex:raise IntegrityError('Bad event JSON') from ex
            if not isinstance(ev,dict) or ev.get('kind') not in ('BIND','REVOKE','DECISION','CONFLICT'):
                raise IntegrityError('Unknown event')
            events.append(ev);prior=head
        self._events=events;self._head=prior
        return dict(count=len(rows),head=prior)

    def append(self, event):
        data=canonical(event)
        if len(data)>MAX_EVENT_BYTES:raise ValueError('Event too large')
        if event.get('kind') not in ('BIND','REVOKE','DECISION','CONFLICT'):raise ValueError('Unsupported event type')
        self.conn.execute('BEGIN IMMEDIATE')
        try:
            # Check latest committed head before append, refusing concurrent drift.
            row=self.conn.execute('SELECT seq,chain_hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
            if row and (row[0]!=len(self._events) or row[1]!=self._head):
                raise IntegrityError('Concurrent or unverified journal change')
            if len(self._events)>=MAX_EVENTS:raise ValueError('Workspace event capacity')
            seq=len(self._events)+1;prev=self._head
            nonce=secrets.token_bytes(12)
            encrypted=self.aead.encrypt(nonce,data,self._aad(seq,prev))
            h=self._chain(seq,prev,nonce,encrypted)
            self.conn.execute('INSERT INTO events VALUES(?,?,?,?,?)',(seq,prev,nonce,encrypted,h))
            self.conn.execute('COMMIT')
            self._events.append(json.loads(data));self._head=h
            return dict(sequence=seq,head=h)
        except Exception:
            self.conn.execute('ROLLBACK');raise

    def conflicted_aliases(self):
        # A contradiction is persistent; this limited release cannot resolve
        # it within the same scope, so an isolated new scope is required.
        return {e['alias'] for e in self._events if e['kind']=='CONFLICT'}

    def bindings(self):
        state={};revoked=set();conflicts=self.conflicted_aliases()
        for e in self._events:
            if e['kind']=='REVOKE':
                if not isinstance(e.get('alias'),str):raise IntegrityError('Invalid revocation')
                state.pop(e['alias'],None);revoked.add(e['alias'])
            elif e['kind']=='CONFLICT':
                state.pop(e['alias'],None)
            elif e['kind']=='BIND':
                if e['alias'] in conflicts:
                    continue
                if not all(k in e for k in ('alias','canonical','definition','source_hash','fact_hashes','model_id','native_roots')):
                    raise IntegrityError('Invalid binding record')
                state[e['alias']]=e;revoked.discard(e['alias'])
        return state

    def revoked_sources(self, alias):
        """Tombstone exact withdrawn definition witnesses across later turns.

        Replaying the same old source after its withdrawal must not silently
        grant it authority again. A genuinely new definition needs a separate
        authenticated source identity and an explicit new admission path.
        """
        return {e['replaces'] for e in self._events
                if e['kind'] == 'REVOKE' and e.get('alias') == alias
                and isinstance(e.get('replaces'), str)}

    def current(self,alias):
        return self.bindings().get(alias)

    def events_count(self):
        return len(self._events)

    def close(self):
        if self.conn:
            self.conn.close();self.conn=None
            self.key=b''

    def __enter__(self):return self
    def __exit__(self,*args):self.close()
