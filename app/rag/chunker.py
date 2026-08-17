from typing import List, Dict

class Chunker:
    @staticmethod
    def chunk_resume(text: str) -> List[Dict]:
        # Very simple section-based chunking by headings
        sections = ['summary', 'education', 'experience', 'skills', 'projects', 'certifications']
        chunks = []
        lower = text.lower()
        for sec in sections:
            if sec in lower:
                # naive extraction: find section heading
                idx = lower.find(sec)
                snippet = text[idx: idx+800]
                chunks.append({'section': sec, 'text': snippet})
        if not chunks:
            # fallback: split by paragraphs
            paras = [p.strip() for p in text.split('\n\n') if p.strip()]
            for i,p in enumerate(paras):
                chunks.append({'section': f'para_{i}', 'text': p[:1000]})
        return chunks
