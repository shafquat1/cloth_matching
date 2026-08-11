import firebase_admin
from firebase_admin import credentials, firestore
import config

_app = None


def get_firebase_app():
    global _app
    if _app is None:
        cred = credentials.Certificate(config.FIREBASE_CREDENTIALS_PATH)
        _app = firebase_admin.initialize_app(cred)
    return _app


def get_firestore():
    get_firebase_app()
    return firestore.client()
