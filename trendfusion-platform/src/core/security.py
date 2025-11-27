# Auth0 JWT Validation logic will go here
import json
from urllib.request import urlopen
from jose import jwt, JWTError
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.core.config import settings

# Define the Security Scheme
security_scheme = HTTPBearer()

class AuthError(Exception):
    def __init__(self, error, status_code):
        self.error = error
        self.status_code = status_code

def get_token_auth_header(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)):
    """Extracts the Bearer token from the header."""
    return credentials.credentials

async def verify_token(token: str = Depends(get_token_auth_header)):
    """
    Validates the JWT against Auth0's JWKS (JSON Web Key Set).
    """
    jsonurl = urlopen(f"https://{settings.AUTH0_DOMAIN}/.well-known/jwks.json")
    jwks = json.loads(jsonurl.read())
    
    try:
        unverified_header = jwt.get_unverified_header(token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid header use detected"
        )
    
    rsa_key = {}
    if "kid" in unverified_header:
        for key in jwks["keys"]:
            if key["kid"] == unverified_header["kid"]:
                rsa_key = {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"]
                }
    
    if rsa_key:
        try:
            payload = jwt.decode(
                token,
                rsa_key,
                algorithms=["RS256"],
                audience=settings.AUTH0_API_AUDIENCE,
                issuer=f"https://{settings.AUTH0_DOMAIN}/"
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token is expired")
        except jwt.JWTClaimsError:
            raise HTTPException(status_code=401, detail="Incorrect claims, check Audience")
        except Exception:
            raise HTTPException(status_code=400, detail="Unable to parse authentication token")
            
    raise HTTPException(status_code=400, detail="Unable to find appropriate key")