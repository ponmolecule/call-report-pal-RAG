import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import anthropic


class RAGEngine:
    def __init__(self, api_key):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        self.chunks = []
        self.matrix = None

    def index(self, chunks):
        self.chunks = chunks
        self.matrix = self.vectorizer.fit_transform([c['text'] for c in chunks])

    def retrieve(self, query, top_k=5):
        if self.matrix is None:
            return []
        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.matrix)[0]
        ranked = sorted(range(len(scores)), key=lambda i: -scores[i])[:top_k]
        return [self.chunks[i] for i in ranked]

    def answer(self, question, history=None):
        if history is None:
            history = []
        chunks = self.retrieve(question)
        context = "\n\n---\n\n".join(c['text'] for c in chunks)
        system = (
            'You are a senior bank analyst and Call Report specialist. '
            'You have deep expertise in FDIC filings, Basel III capital rules, '
            'IRRBB, NMD behavioral modeling, and Treasury ALM. '
            'Answer precisely using the provided Call Report data. '
            'Always cite the reporting period when mentioning figures. '
            'Use proper banking terminology (NIM, CET1, ALLL, GSIB surcharge, etc.). '
            'If the data does not support a full answer, say so clearly.'
        )
        msgs = (history or [])[-8:] + [{'role': 'user', 'content': 'Context:\n' + context + '\n\nQuestion: ' + question}]
        resp = self.client.messages.create(model='claude-sonnet-4-6', max_tokens=1000, system=system, messages=msgs)
        return resp.content[0].text