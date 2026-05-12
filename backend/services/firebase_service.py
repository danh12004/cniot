import firebase_admin

from firebase_admin import credentials
from firebase_admin import firestore

from datetime import datetime

cred = credentials.Certificate(
    "firebase_key.json"
)

firebase_admin.initialize_app(cred)

db = firestore.client()

def save_log(name, status):

    db.collection("logs").add({
        "name": name,
        "status": status,
        "time": datetime.now()
    })