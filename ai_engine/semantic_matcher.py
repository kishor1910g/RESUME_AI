"""Compare the meaning of a job description and a resume.

Main method: the all-MiniLM-L6-v2 sentence model on the CPU.
Backup method (if the model cannot load): TF-IDF word similarity."""
import logging
import threading

import config

MODEL = "Sentence model (all-MiniLM-L6-v2)"
BACKUP = "TF-IDF backup (word overlap)"
log = logging.getLogger("resume_ai")


def chunks(text, size=120):
    """The model reads only short pieces, so split long text."""
    words = text.split()
    return [" ".join(words[i:i + size])
            for i in range(0, len(words), size)] or [""]


class SemanticMatcher:
    def __init__(self, use_model=True):
        self.use_model = use_model
        self._model = None
        self._lock = threading.Lock()

    def _load(self):
        with self._lock:
            if self._model is None and self.use_model:
                try:
                    from sentence_transformers import SentenceTransformer
                    try:  # already downloaded: works without internet
                        self._model = SentenceTransformer(
                            config.MODEL_NAME, device="cpu",
                            local_files_only=True)
                    except Exception:
                        self._model = SentenceTransformer(
                            config.MODEL_NAME, device="cpu")
                except Exception as error:
                    log.warning("AI model unavailable, using TF-IDF: %s", error)
                    self.use_model = False
        return self._model

    @property
    def method(self):
        return MODEL if self._load() is not None else BACKUP

    def score(self, job_text, resume_text):
        """Return (score 0-100, method, closest resume passage)."""
        method = self.method
        job_parts, parts = chunks(job_text), chunks(resume_text)
        if method == MODEL:
            vectors = self._model.encode(job_parts + parts,
                                         normalize_embeddings=True)
            table = vectors[:len(job_parts)] @ vectors[len(job_parts):].T
            # Each part of the job takes its best matching resume passage.
            value = float(table.max(axis=1).mean())
            best = int(table.max(axis=0).argmax())
        else:
            from sklearn.feature_extraction.text import TfidfVectorizer
            vectorizer = TfidfVectorizer(stop_words="english",
                                         sublinear_tf=True)
            try:
                matrix = vectorizer.fit_transform(
                    [job_text, resume_text] + parts)
            except ValueError:  # no usable words
                return 0.0, method, ""
            value = float((matrix[0] @ matrix[1].T).toarray()[0, 0])
            best = int((matrix[2:] @ matrix[0].T).toarray().argmax())
        value = min(max(value, 0.0), 1.0)
        return round(value * 100, 1), method, parts[best][:400]
