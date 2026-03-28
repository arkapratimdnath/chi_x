"""Firebase Authentication middleware — verifies ID tokens from the frontend."""
import logging
import os

logger = logging.getLogger(__name__)

_app_initialized = False


def _init_firebase():
    global _app_initialized
    if not _app_initialized:
        import firebase_admin
        from firebase_admin import credentials

        service_account_path = os.environ.get("FIREBASE_SERVICE_ACCOUNT_PATH", "")
        if service_account_path and os.path.exists(service_account_path):
            cred = credentials.Certificate(service_account_path)
            firebase_admin.initialize_app(cred)
        else:
            # Use Application Default Credentials (on Cloud Run)
            firebase_admin.initialize_app()

        _app_initialized = True
        logger.info("Firebase Admin SDK initialized")


async def verify_firebase_token(authorization: str = "") -> dict:
    """
    Verify a Firebase ID token from the Authorization header.
    Returns the decoded token payload with uid, email, etc.
    """
    from fastapi import HTTPException, Header

    _init_firebase()
    from firebase_admin import auth

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Authorization header is required",
        )

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Authorization header must be 'Bearer <token>'",
        )

    token = authorization.split(" ", 1)[1]

    try:
        decoded = auth.verify_id_token(token)
        logger.info(f"Token verified for user: {decoded.get('uid')}")
        return decoded
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid ID token")
    except auth.ExpiredIdTokenError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except Exception as e:
        logger.exception("Token verification error")
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")
