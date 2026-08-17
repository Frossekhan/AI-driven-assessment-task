from app.rag.retriever import retrieve_relevant_resume_context
from pprint import pprint

res = retrieve_relevant_resume_context(1, 'What Python experience does this candidate have?', top_k=5)
print('RAG retrieve results:')
pprint(res)
