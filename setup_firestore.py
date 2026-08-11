"""
Firestore setup & connection verifier.
Run this once after filling in .env and placing serviceAccountKey.json.

Usage:
    python3 setup_firestore.py
"""

import os
import sys

# ── 1. Load config ────────────────────────────────────────────────────────────
from dotenv import load_dotenv
load_dotenv()

PROJECT_ID          = os.getenv("FIREBASE_PROJECT_ID", "")
CREDENTIALS_PATH    = os.getenv("FIREBASE_CREDENTIALS_PATH", "serviceAccountKey.json")

print("=" * 60)
print("  Cloth Matching — Firestore Setup Verifier")
print("=" * 60)

# ── 2. Check .env values ─────────────────────────────────────────────────────
errors = []
if not PROJECT_ID:
    errors.append("FIREBASE_PROJECT_ID is not set in .env")
if not os.path.exists(CREDENTIALS_PATH):
    errors.append(f"Service account key not found at: {CREDENTIALS_PATH}")

if errors:
    print("\n❌  Missing configuration:")
    for e in errors:
        print(f"    • {e}")
    print("\nFix the issues above, then re-run this script.")
    sys.exit(1)

print(f"\n✅  Project ID      : {PROJECT_ID}")
print(f"✅  Credentials     : {CREDENTIALS_PATH}")

# ── 3. Connect to Firebase ────────────────────────────────────────────────────
print("\n⏳  Connecting to Firebase …")
try:
    import firebase_admin
    from firebase_admin import credentials, firestore

    cred = credentials.Certificate(CREDENTIALS_PATH)
    app  = firebase_admin.initialize_app(cred)
    db   = firestore.client()
    print("✅  Firebase Admin SDK connected.")
except Exception as exc:
    print(f"❌  Firebase connection failed: {exc}")
    sys.exit(1)

# ── 4. Firestore read/write test ──────────────────────────────────────────────
print("\n⏳  Testing Firestore read/write …")
try:
    test_ref = db.collection("_setup_test").document("ping")
    test_ref.set({"status": "ok"})
    doc = test_ref.get()
    assert doc.to_dict()["status"] == "ok"
    test_ref.delete()
    print("✅  Firestore read/write OK.")
except Exception as exc:
    print(f"❌  Firestore test failed: {exc}")
    print("    Make sure Firestore is enabled in Native mode in the Firebase Console.")
    sys.exit(1)

# ── 5. Check clothing_articles collection ────────────────────────────────────
print("\n⏳  Checking 'clothing_articles' collection …")
try:
    docs = list(db.collection("clothing_articles").limit(1).stream())
    if docs:
        print(f"✅  Collection exists with at least 1 document.")
    else:
        print("ℹ️   Collection 'clothing_articles' is empty — that's fine, add items via the app.")
except Exception as exc:
    print(f"⚠️   Could not read collection: {exc}")

# ── 6. Summary & next steps ───────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  ✅  All checks passed — Firestore is ready!")
print("=" * 60)
print("""
Next step — create the Vector Index in Firebase Console:

  1. Go to: https://console.firebase.google.com
  2. Select your project → Firestore Database → Indexes tab
  3. Click "Add Index" → choose "Vector Index"
  4. Fill in:
       Collection ID  : clothing_articles
       Field path     : embedding
       Query scope    : Collection
       Dimension      : 768
  5. Click "Create" and wait ~1-2 minutes for it to build.

Once the index is ready, launch the app:
  streamlit run main.py
""")
