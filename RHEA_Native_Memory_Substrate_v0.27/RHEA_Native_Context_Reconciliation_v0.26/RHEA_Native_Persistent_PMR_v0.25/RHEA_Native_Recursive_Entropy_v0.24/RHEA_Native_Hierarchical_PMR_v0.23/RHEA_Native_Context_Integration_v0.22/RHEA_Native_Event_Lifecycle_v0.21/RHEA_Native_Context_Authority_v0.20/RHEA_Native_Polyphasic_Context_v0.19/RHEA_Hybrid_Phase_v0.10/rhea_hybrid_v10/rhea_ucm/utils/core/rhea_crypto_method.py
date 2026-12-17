"""RHEA CryptoMethod v0.1: research-only, process-local cryptographic authority."""
import secrets
import struct
import threading
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes, hmac

class RHEACryptoMethod:
    MAX_RECORDS = 1 << 20
    MAX_BYTES = 1 << 30
    MAX_PAYLOAD = 1 << 20

    def __init__(self):
        self._root = secrets.token_bytes(32)
        self._lock = threading.RLock()
        self._epoch = 0
        self._counter = 0
        self._bytes = 0
        self._closed = False

    @staticmethod
    def _field(value):
        if not isinstance(value, str) or not value:
            raise ValueError('nonempty string required')
        raw = value.encode('utf-8')
        if len(raw) > 4096:
            raise ValueError('field too long')
        return struct.pack('>I', len(raw)) + raw

    def _domain(self, context, purpose):
        return self._field(context) + self._field(purpose)

    def _key(self, epoch, domain):
        # SP 800-108 counter-mode KDF, HMAC-SHA384, one output block.
        mac = hmac.HMAC(self._root, hashes.SHA384())
        mac.update(b'\x00\x00\x00\x01RHEA-CryptoMethod/v1/AES256GCM\x00'
                   + struct.pack('>Q', epoch) + domain + struct.pack('>I', 256))
        return mac.finalize()[:32]

    def _check(self):
        if self._closed:
            raise RuntimeError('authority closed')

    def reseal(self):
        with self._lock:
            self._check()
            if self._epoch == (1 << 64) - 1:
                raise OverflowError('epoch exhausted')
            self._epoch += 1
            self._counter = self._bytes = 0
            return self._epoch

    def seal(self, plaintext, *, context, purpose):
        if not isinstance(plaintext, bytes) or len(plaintext) > self.MAX_PAYLOAD:
            raise ValueError('invalid payload')
        domain = self._domain(context, purpose)
        with self._lock:
            self._check()
            if self._counter >= self.MAX_RECORDS or self._bytes + len(plaintext) > self.MAX_BYTES:
                self.reseal()
            self._counter += 1
            self._bytes += len(plaintext)
            nonce = struct.pack('>IQ', 0, self._counter)
            header = b'RCM1' + struct.pack('>Q', self._epoch) + nonce
            return header + AESGCM(self._key(self._epoch, domain)).encrypt(nonce, plaintext, header + domain)

    def open(self, record, *, context, purpose):
        domain = self._domain(context, purpose)
        if not isinstance(record, bytes) or not 40 <= len(record) <= 40 + self.MAX_PAYLOAD or record[:4] != b'RCM1':
            raise ValueError('invalid record')
        header = record[:24]
        epoch = struct.unpack('>Q', header[4:12])[0]
        nonce = header[12:24]
        with self._lock:
            self._check()
            if epoch > self._epoch:
                raise ValueError('unknown epoch')
            return AESGCM(self._key(epoch, domain)).decrypt(nonce, record[24:], header + domain)

    def close(self):
        with self._lock:
            self._closed = True
            self._root = None  # reference release, not guaranteed zeroization

    def __reduce__(self):
        raise TypeError('authority cannot be serialized')
