"""
Creates the required Firestore vector index for clothing_articles.embedding (dim=768).
Run once: /usr/local/bin/python3 create_index.py
"""
import sys
from dotenv import load_dotenv
load_dotenv()

import config

if not config.FIREBASE_PROJECT_ID or not config.FIREBASE_CREDENTIALS_PATH:
    print("❌  Set FIREBASE_PROJECT_ID and FIREBASE_CREDENTIALS_PATH in .env first.")
    sys.exit(1)

from google.oauth2 import service_account
from google.cloud.firestore_admin_v1 import FirestoreAdminClient
from google.cloud.firestore_admin_v1.types import Index, CreateIndexRequest

print(f"Creating vector index on project: {config.FIREBASE_PROJECT_ID}")

creds = service_account.Credentials.from_service_account_file(
    config.FIREBASE_CREDENTIALS_PATH,
    scopes=["https://www.googleapis.com/auth/cloud-platform"],
)

admin_client = FirestoreAdminClient(credentials=creds)

parent = (
    f"projects/{config.FIREBASE_PROJECT_ID}"
    f"/databases/(default)/collectionGroups/clothing_articles"
)

index = Index(
    query_scope=Index.QueryScope.COLLECTION,
    fields=[
        Index.IndexField(
            field_path="embedding",
            vector_config=Index.IndexField.VectorConfig(
                dimension=768,
                flat=Index.IndexField.VectorConfig.FlatIndex(),
            ),
        )
    ],
)

try:
    operation = admin_client.create_index(
        request=CreateIndexRequest(parent=parent, index=index)
    )
    print("⏳  Index creation started. Waiting for it to finish (~1-2 min)…")
    result = operation.result(timeout=180)
    print(f"✅  Vector index created: {result.name}")
    print("\nYou can now use the app — vector search is ready.")
except Exception as e:
    if "already exists" in str(e).lower():
        print("✅  Index already exists — no action needed.")
    else:
        print(f"❌  Failed: {e}")
        sys.exit(1)
