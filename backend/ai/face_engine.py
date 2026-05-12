import insightface
import numpy as np

from sklearn.metrics.pairwise import cosine_similarity

class FaceEngine:

    def __init__(self):

        self.app = insightface.app.FaceAnalysis()

        # CPU MODE
        self.app.prepare(ctx_id=-1)

        self.embeddings = []
        self.labels = []

    # ADD EMBEDDING

    def add_embedding(self, name, embedding):

        self.embeddings.append(embedding)

        self.labels.append(name)

    # DETECT FACE

    def detect(self, image):

        return self.app.get(image)

    # RECOGNIZE

    def recognize(self, embedding, threshold=0.5):

        if len(self.embeddings) == 0:

            return "Unknown"

        similarities = cosine_similarity(
            [embedding],
            self.embeddings
        )[0]

        idx = np.argmax(similarities)

        score = similarities[idx]

        if score > threshold:

            return self.labels[idx]

        return "Unknown"