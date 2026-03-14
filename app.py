from __future__ import annotations

import os
from typing import Dict, Any

from flask import Flask, jsonify
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
import psycopg2

app = Flask(__name__)

_db_config: Dict[str, Any] | None = None


def _secret_client() -> SecretClient:
    key_vault_url = os.getenv("KEY_VAULT_URL")
    if not key_vault_url:
        raise RuntimeError("KEY_VAULT_URL ortam degiskeni ayarlanmis olmali")

    credential = DefaultAzureCredential(exclude_interactive_browser_credential=True)
    return SecretClient(vault_url=key_vault_url, credential=credential)


def _get_secret(name: str) -> str:
    # Once secrets are cached, keep using cache to avoid repeated Key Vault calls
    client = _secret_client()
    secret = client.get_secret(name)
    if not secret.value:
        raise RuntimeError(f"{name} gizli degeri bos")
    return secret.value


def _load_db_config() -> Dict[str, Any]:
    # Prefer DATABASE_URL if provided via env or Key Vault
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        try:
            db_url = _get_secret("DATABASE_URL")
        except Exception:
            db_url = None

    if db_url:
        return {"dsn": db_url}

    def _get(name: str, default: str | None = None) -> str:
        value = os.getenv(name)
        if value:
            return value
        try:
            return _get_secret(name)
        except Exception:
            if default is not None:
                return default
            raise

    return {
        "host": _get("PGHOST"),
        "port": _get("PGPORT", "5432"),
        "dbname": _get("PGDATABASE"),
        "user": _get("PGUSER"),
        "password": _get("PGPASSWORD"),
    }


def _get_db_config() -> Dict[str, Any]:
    global _db_config
    if _db_config is None:
        _db_config = _load_db_config()
    return _db_config


def _check_db_connection() -> None:
    config = _get_db_config()
    if "dsn" in config:
        conn = psycopg2.connect(config["dsn"], connect_timeout=5)
    else:
        conn = psycopg2.connect(connect_timeout=5, **config)

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
    finally:
        conn.close()


@app.route("/")
def index():
    return jsonify({"message": "ok"})


@app.route("/hello")
def hello():
    try:
        _check_db_connection()
        return jsonify({"message": "hello", "db": "ok"})
    except Exception as exc:
        return jsonify({"message": "hello", "db": "error", "error": str(exc)}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
