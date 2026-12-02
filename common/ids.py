import uuid
import hashlib

NAMESPACE = uuid.NAMESPACE_URL

def stable_chunk_id(source, page, chunk_index):
    value = f"{source}|{page}|{chunk_index}"
    return str(uuid.uuid5(NAMESPACE, value))

def content_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
