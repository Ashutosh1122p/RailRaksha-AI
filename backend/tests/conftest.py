import os

# app.core.config ko ye values chahiye; tests asli MySQL se connect nahi karte
for key in ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME"):
    os.environ.setdefault(key, "test")
