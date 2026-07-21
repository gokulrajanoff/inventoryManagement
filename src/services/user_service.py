"""User service layer — encapsulates all business logic for users."""
from typing import Optional
from datetime import datetime, timedelta
import bcrypt
from jose import JWTError, jwt

from src.models.user import User, UserCreate, UserLogin
from src.database.mongodb import Database
from src.config.settings import settings

SECRET_KEY = getattr(settings, "SECRET_KEY", "supersecretkey")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24


class UserService:
    """Service class for user-related business logic."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def _hash_password(self, password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    def _decode_token(self, token: str) -> dict:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    async def create_user(self, user: UserCreate) -> User:
        hashed_password = self._hash_password(user.password)
        return await self._db.create_user(user, hashed_password)

    async def get_user_by_username(self, username: str) -> Optional[User]:
        return await self._db.get_user_by_username(username)

    async def get_user_by_email(self, email: str) -> Optional[User]:
        return await self._db.get_user_by_email(email)

    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        return await self._db.get_user_by_id(user_id)

    async def authenticate_user(self, username: str, password: str) -> Optional[User]:
        user = await self.get_user_by_username(username)
        if user is None:
            return None
        if not self._verify_password(password, user.hashed_password):
            return None
        return user