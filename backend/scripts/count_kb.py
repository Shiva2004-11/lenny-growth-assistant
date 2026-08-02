from pathlib import Path
from vectorstore.faiss_store import FAISSVectorStore

kb = Path('..') / 'knowledge_base' / 'lennys-podcast-transcripts'
episodes = kb / 'episodes'
index = kb / 'index'

episode_count = sum(1 for p in episodes.iterdir() if p.is_dir()) if episodes.exists() else 0
index_count = sum(1 for p in index.glob('*.md')) if index.exists() else 0

vector_db = FAISSVectorStore()
vector_db.load()

chunks = len(vector_db.documents)
faiss_ntotal = vector_db.index.ntotal if hasattr(vector_db.index, 'ntotal') else 0

faiss_path = Path('vectorstore') / 'index.faiss'
documents_path = Path('vectorstore') / 'documents.pkl'
bm25_path = Path('vectorstore') / 'bm25.pkl'

print('episodes_processed:', episode_count)
print('index_pages:', index_count)
print('chunks_created:', chunks)
print('faiss_ntotal:', faiss_ntotal)
print('faiss_index_saved:', faiss_path.exists())
print('documents_pkl_saved:', documents_path.exists())
print('bm25_saved:', bm25_path.exists())
print('faiss_mtime:', faiss_path.stat().st_mtime if faiss_path.exists() else None)
print('documents_mtime:', documents_path.stat().st_mtime if documents_path.exists() else None)
