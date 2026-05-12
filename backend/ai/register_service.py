import pickle
import os

os.makedirs(
    "data/embeddings",
    exist_ok=True
)

# SAVE EMBEDDING

def save_face(name, embedding):

    path = f"data/embeddings/{name}.pkl"

    embeddings = []

    # nếu đã có file
    if os.path.exists(path):

        with open(path, "rb") as f:

            embeddings = pickle.load(f)

    # thêm embedding mới
    embeddings.append(embedding)

    # save lại
    with open(path, "wb") as f:

        pickle.dump(
            embeddings,
            f
        )