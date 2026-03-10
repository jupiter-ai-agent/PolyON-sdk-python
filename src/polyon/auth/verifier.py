"""OIDC JWT verification using JWKS from Keycloak internal endpoint."""

from __future__ import annotations

import time
import threading
from dataclasses import dataclass, field
from typing import Any

import httpx
import jwt
from jwt import PyJWKClient

from ..config import AuthConfig


@dataclass
class Claims:
    """Decoded JWT claims from a PolyON OIDC token."""

    sub: str = ""
    preferred_username: str = ""
    email: str = ""
    name: str = ""
    given_name: str = ""
    family_name: str = ""
    realm_roles: list[str] = field(default_factory=list)
    resource_access: dict[str, list[str]] = field(default_factory=dict)
    issuer: str = ""
    expires_at: int = 0
    issued_at: int = 0
    raw: dict[str, Any] = field(default_factory=dict)

    def has_role(self, role: str) -> bool:
        """Check if user has a realm role."""
        return role in self.realm_roles

    def has_client_role(self, client: str, role: str) -> bool:
        """Check if user has a client role."""
        return role in self.resource_access.get(client, [])


class Verifier:
    """Validates OIDC JWTs using JWKS from Keycloak.

    Usage:
        verifier = Verifier(cfg.auth)
        claims = verifier.verify(token_string)
    """

    def __init__(self, cfg: AuthConfig):
        self.issuer = cfg.issuer
        self.client_id = cfg.client_id
        self.jwks_uri = cfg.jwks_uri  # internal URL
        self._jwk_client: PyJWKClient | None = None
        self._lock = threading.Lock()

    @property
    def jwk_client(self) -> PyJWKClient:
        if self._jwk_client is None:
            with self._lock:
                if self._jwk_client is None:
                    self._jwk_client = PyJWKClient(
                        self.jwks_uri,
                        cache_jwk_set=True,
                        lifespan=300,  # cache 5 minutes
                    )
        return self._jwk_client

    def verify(self, token: str) -> Claims:
        """Verify a JWT string and return Claims.

        Raises:
            jwt.InvalidTokenError: If token is invalid, expired, or signature fails.
        """
        signing_key = self.jwk_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=self.issuer,
            options={"verify_aud": False},  # Keycloak audience varies
        )

        realm_roles = payload.get("realm_access", {}).get("roles", [])
        resource_access = {}
        for client, data in payload.get("resource_access", {}).items():
            resource_access[client] = data.get("roles", [])

        return Claims(
            sub=payload.get("sub", ""),
            preferred_username=payload.get("preferred_username", ""),
            email=payload.get("email", ""),
            name=payload.get("name", ""),
            given_name=payload.get("given_name", ""),
            family_name=payload.get("family_name", ""),
            realm_roles=realm_roles,
            resource_access=resource_access,
            issuer=payload.get("iss", ""),
            expires_at=payload.get("exp", 0),
            issued_at=payload.get("iat", 0),
            raw=payload,
        )

    def token_exchange(self, code: str, redirect_uri: str) -> dict[str, Any]:
        """Exchange an authorization code for tokens.

        Uses the internal token endpoint (server-to-server).
        Only works with confidential clients (client_secret required).
        """
        from ..config import AuthConfig

        resp = httpx.post(
            self.issuer.replace("/realms/", "/realms/").rstrip("/")
            + "/protocol/openid-connect/token"
            if not hasattr(self, "_token_endpoint")
            else self._token_endpoint,
            data={
                "grant_type": "authorization_code",
                "client_id": self.client_id,
                "code": code,
                "redirect_uri": redirect_uri,
            },
            timeout=10.0,
        )
        resp.raise_for_status()
        return resp.json()


# ── Context helper for frameworks ──

_request_claims_attr = "_polyon_claims"


def get_claims(request: Any) -> Claims | None:
    """Get Claims from a request object (works with Django, Flask, etc.)."""
    return getattr(request, _request_claims_attr, None)
