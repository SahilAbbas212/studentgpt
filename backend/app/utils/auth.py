"""Compatibility imports for the shared authentication implementation."""
from app.api.auth import create_token, hash_password, verify_password

__all__ = ["create_token", "hash_password", "verify_password"]
