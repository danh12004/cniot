import pickle
import glob
import cv2
import os
import time

from ai.unlock_service import unlock_door
from services.firebase_service import save_attendance
from services.telegram_service import (
    send_message,
    send_photo
)

last_log_time = {}

COOLDOWN = 30


def load_embeddings(engine):

    files = glob.glob(
        "data/embeddings/*.pkl"
    )

    for file in files:

        name = file.split("\\")[-1].replace(".pkl", "")

        with open(file, "rb") as f:

            embeddings = pickle.load(f)

            for emb in embeddings:
                engine.add_person(name, emb)


def should_log(name):

    current = time.time()

    if name not in last_log_time:
        last_log_time[name] = current
        return True

    if current - last_log_time[name] > COOLDOWN:
        last_log_time[name] = current
        return True

    return False


def start_recognition(camera, engine):

    load_embeddings(engine)

    while True:

        frame = camera.read()

        if frame is None:
            continue

        faces = engine.detect_faces(frame)

        for face in faces:

            embedding = face.embedding

            bbox = face.bbox.astype(int)

            x1, y1, x2, y2 = bbox

            name = engine.recognize(embedding)

            color = (0,255,0)

            if name == "Unknown":
                color = (0,0,255)

            cv2.rectangle(
                frame,
                (x1,y1),
                (x2,y2),
                color,
                2
            )

            cv2.putText(
                frame,
                name,
                (x1, y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                color,
                2
            )

            if should_log(name):

                if name != "Unknown":

                    unlock_door(name)

                    save_attendance(
                        name,
                        "authorized"
                    )

                else:

                    os.makedirs(
                        "data/unknown",
                        exist_ok=True
                    )

                    image_path = (
                        f"data/unknown/{int(time.time())}.jpg"
                    )

                    cv2.imwrite(image_path, frame)

                    send_message(
                        "⚠️ Unknown person detected"
                    )

                    send_photo(image_path)

                    save_attendance(
                        "Unknown",
                        "unauthorized"
                    )

        cv2.imshow("Smart Lock System", frame)

        key = cv2.waitKey(1)

        if key == ord("q"):
            break

    camera.release()

    cv2.destroyAllWindows()