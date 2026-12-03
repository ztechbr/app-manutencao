"""Volume privado de evidências cifradas com AES-256-GCM (ADR-002/ADR-004, RNF12).

Formato: b"MLE1" + versão da chave (1 byte) + nonce (12 bytes) + ciphertext||tag.
Os dados associados vinculam o arquivo ao ID e ao hash do registro. A chave de arquivo é aleatória,
nunca derivada de nome fornecido pelo usuário.
"""

import hashlib
import os
import secrets
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC = b"MLE1"


class EvidenceIntegrityError(Exception):
    pass


class EvidenceStore:
    def __init__(self, root: Path, key: bytes, key_version: int = 1) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self._aead = AESGCM(key)
        self.key_version = key_version

    def _path(self, storage_key: str) -> Path:
        if not storage_key.isalnum():
            raise ValueError("chave de armazenamento inválida")
        return self.root / storage_key[:2] / f"{storage_key}.mle"

    def put(self, record_id: str, sha256: str, data: bytes) -> str:
        """Grava em temporário, sincroniza e promove atomicamente no mesmo volume."""
        if hashlib.sha256(data).hexdigest() != sha256:
            raise EvidenceIntegrityError("hash divergente")
        storage_key = secrets.token_hex(20)
        final = self._path(storage_key)
        final.parent.mkdir(parents=True, exist_ok=True)
        nonce = secrets.token_bytes(12)
        blob = MAGIC + bytes([self.key_version]) + nonce + self._aead.encrypt(
            nonce, data, f"{record_id}:{sha256}".encode())
        tmp = final.with_suffix(".tmp")
        with tmp.open("wb") as handle:
            handle.write(blob)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, final)
        return storage_key

    def get(self, storage_key: str, record_id: str, sha256: str) -> bytes:
        blob = self._path(storage_key).read_bytes()
        if blob[:4] != MAGIC:
            raise EvidenceIntegrityError("formato desconhecido")
        nonce, body = blob[5:17], blob[17:]
        try:
            data = self._aead.decrypt(nonce, body, f"{record_id}:{sha256}".encode())
        except Exception as exc:
            raise EvidenceIntegrityError("falha de autenticação do arquivo") from exc
        if hashlib.sha256(data).hexdigest() != sha256:
            raise EvidenceIntegrityError("hash divergente após leitura")
        return data

    def exists(self, storage_key: str) -> bool:
        return self._path(storage_key).exists()

    def delete(self, storage_key: str) -> None:
        self._path(storage_key).unlink(missing_ok=True)

    def orphans(self, known: set[str]) -> list[str]:
        """Arquivos sem referência no banco: candidatos a quarentena, nunca expurgo automático."""
        found = []
        for path in self.root.glob("*/*.mle"):
            if path.stem not in known:
                found.append(path.stem)
        for tmp in self.root.glob("*/*.tmp"):
            found.append(f"tmp:{tmp.name}")
        return sorted(found)
