from langchain_text_splitters import RecursiveCharacterTextSplitter
from common.ids import stable_chunk_id, content_hash

def fixed_token_chunks(text, chunk_size=512, overlap=50):
    words = text.split()
    step = chunk_size - overlap
    chunks = []
    for start in range(0, len(words), step):
        piece = " ".join(words[start:start + chunk_size])
        if piece:
            chunks.append(piece)
    return chunks

def recursive_chunks(text, chunk_size=512, overlap=50):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        length_function=lambda x: len(x.split()),
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    return splitter.split_text(text)

def sentence_chunks(text):
    sentences = text.replace("!", ".").replace("?", ".").split(".")
    return [s.strip() for s in sentences if s.strip()]

def create_chunks(documents):
    all_chunks = []
    for document in documents:
        pieces = recursive_chunks(document["text"])
        for index, piece in enumerate(pieces):
            all_chunks.append({
                "id": stable_chunk_id(document["source"], document["page"], index),
                "source": document["source"],
                "page": document["page"],
                "section": piece.splitlines()[0][:100],
                "created_date": document["created_date"],
                "chunk_index": index,
                "doc_type": document["doc_type"],
                "word_count": len(piece.split()),
                "content_hash": content_hash(piece),
                "text": piece
            })
    return all_chunks
