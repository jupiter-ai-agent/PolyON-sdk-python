# PolyON SDK for Python

PolyON Platform(PP) 모듈 개발을 위한 Python SDK.

PRC(Platform Resource Claim)로 프로비저닝된 자원에 쉽게 접근하고,
PP 표준 패턴(OIDC 인증, Health Check 등)을 자동화합니다.

## 설치

```bash
pip install polyon-sdk
```

## Quick Start

```python
import polyon
from polyon.auth import Verifier
from polyon.health import health_response

# PRC 환경변수 자동 로드
cfg = polyon.load()

# OIDC 토큰 검증
verifier = Verifier(cfg.auth)
claims = verifier.verify(token)
print(f"User: {claims.preferred_username}, Roles: {claims.realm_roles}")

# Health check
code, body = health_response()  # → 200, {"status": "ok", ...}
```

## Odoo 예시

```python
# Odoo addon에서 사용
import polyon

cfg = polyon.load()

# OIDC 토큰 교환 (서버 백채널)
verifier = Verifier(cfg.auth)
claims = verifier.verify(id_token)

# DB 접속 정보 (PRC가 자동 주입)
print(cfg.database.url)   # postgres://mod_odoo:xxx@polyon-db:5432/polyon_odoo
print(cfg.auth.issuer)    # https://sso.cmars.com/realms/polyon
```

## 패키지 구조

| 패키지 | 용도 |
|--------|------|
| `polyon` | Config 자동 파싱 (PRC 환경변수) |
| `polyon.auth` | OIDC 토큰 검증 (PyJWT + JWKS) |
| `polyon.health` | 표준 /health 엔드포인트 |
| `polyon.storage` | S3 파일 접근 (boto3 optional) |
| `polyon.directory` | LDAP 사용자 조회 (python-ldap optional) |

## 규격

- [PRC Provider Reference](https://github.com/jupiter-ai-agent/PolyON-platform/blob/main/docs/prc-provider-reference.md)
- [Module Spec](https://github.com/jupiter-ai-agent/PolyON-platform/blob/main/docs/module-spec.md)

## 라이선스

MIT — Triangle.s
