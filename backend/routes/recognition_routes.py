from fastapi import APIRouter
from pydantic import BaseModel

import base64
import cv2
import numpy as np
import pickle
import glob
import os
import time

from ai.face_engine import FaceEngine
from ai.register_service import save_face

from services.telegram_service import (
    send_message,
    send_photo
)

from services.firebase_service import (
    save_log
)

router = APIRouter()

engine = FaceEngine()

# LOAD EMBEDDINGS

files = glob.glob("data/embeddings/*.pkl")

for file in files:

    name = os.path.basename(file).replace(".pkl","")

    with open(file, "rb") as f:

        embeddings = pickle.load(f)

        for emb in embeddings:
            engine.add_embedding(name, emb)

class ImageRequest(BaseModel):

    image: str

class RegisterRequest(BaseModel):

    name: str
    image: str

# BASE64 -> IMAGE

def decode_image(base64_string):

    image_data = base64.b64decode(base64_string)

    np_arr = np.frombuffer(
        image_data,
        np.uint8
    )

    image = cv2.imdecode(
        np_arr,
        cv2.IMREAD_COLOR
    )

    return image

# REGISTER

@router.post("/register")

def register_face(data: RegisterRequest):

    image = decode_image(data.image)

    faces = engine.detect(image)

    if len(faces) == 0:

        return {
            "status": "error",
            "message": "No face detected"
        }

    face = faces[0]

    save_face(
        data.name,
        face.embedding
    )

    engine.add_embedding(
        data.name,
        face.embedding
    )

    return {
        "status": "success"
    }

# RECOGNIZE

@router.post("/recognize")

def recognize_face(data: ImageRequest):

    image = decode_image(data.image)

    faces = engine.detect(image)

    if len(faces) == 0:

        return {
            "status": "no_face"
        }

    face = faces[0]

    name = engine.recognize(
        face.embedding
    )

    # AUTHORIZED

    if name != "Unknown":

        save_log(
            name,
            "authorized"
        )

        return {
            "status": "authorized",
            "name": name
        }

    # UNKNOWN

    else:

        os.makedirs(
            "data/unknown",
            exist_ok=True
        )

        image_path = (
            f"data/unknown/{int(time.time())}.jpg"
        )

        cv2.imwrite(
            image_path,
            image
        )

        # SEND TELEGRAM

        send_message(
            "⚠️ Unknown person detected"
        )

        send_photo(image_path)

        save_log(
            "Unknown",
            "unauthorized"
        )

        return {
            "status": "unauthorized",
            "name": "Unknown"
        }