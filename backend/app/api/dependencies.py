from typing import Annotated

from authx import TokenPayload
from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from passlib.context import CryptContext

from app.core.auth import auth
from app.core.security import get_crypt_context
from app.db.engine import AsyncSessionLocal
from app.db.session import get_session

DatabaseDependency = Annotated[AsyncSessionLocal, Depends(get_session)]
LoginDependency = Annotated[OAuth2PasswordRequestForm, Depends()]
CryptContextDependency = Annotated[CryptContext, Depends(get_crypt_context)]
TokenPayloadDependency = Annotated[TokenPayload, Depends(auth.access_token_required)]
