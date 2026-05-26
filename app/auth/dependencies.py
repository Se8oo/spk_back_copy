from fastapi import Depends, HTTPException, Cookie
from sqlalchemy.orm import Session
from starlette import status
from app.db import get_db
from app.users.models import User
import jwt
from app.config import settings

JWKS_URL = f"{settings.KEYCLOAK_URL}/realms/{settings.KEYCLOAK_REALM}/protocol/openid-connect/certs"
USER_INFO_URL = f"{settings.KEYCLOAK_URL}/realms/{settings.KEYCLOAK_REALM}/protocol/openid-connect/userinfo"

def _is_cas(string: str) -> bool:
    return string == "cas"

def get_current_user(
    db: Session = Depends(get_db),
    KEYCLOAK_TOKEN: str = Cookie(None),
) -> User:
    if not KEYCLOAK_TOKEN:
        print("Brak tokena Keycloak w ciasteczkach")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Brak aktywnej sesji Keycloak (brak ciasteczka)"
        )    
    try:
        jwks_client = jwt.PyJWKClient(JWKS_URL)
        signing_key = jwks_client.get_signing_key_from_jwt(KEYCLOAK_TOKEN)
        payload = jwt.decode(
            KEYCLOAK_TOKEN,
            signing_key.key,
            algorithms=["RS256"],
            audience="account"
        )

        user = db.query(User).filter(User.email == payload["email"]).first()
        if user:
            return user
        user = User(
            email=payload.get("email"),
            name=payload.get("given_name", ""),
            surname=payload.get("family_name", ""),
        )

        if _is_cas(payload.get("idp", "")):
            user.cas_id = payload["sub"]

        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token wygasł")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token jest uszkodzony lub niepoprawny")
    
def get_or_create_user(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> User:
    return current_user