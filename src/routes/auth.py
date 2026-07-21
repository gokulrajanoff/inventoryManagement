"""Authentication API routes."""
from fastapi import APIRouter, HTTPException, Depends, status, Header
from datetime import timedelta

from src.models.user import UserCreate, UserLogin
from src.services.user_service import UserService, ACCESS_TOKEN_EXPIRE_MINUTES
from src.database.mongodb import db

router = APIRouter(prefix="/auth", tags=["auth"])


def get_user_service() -> UserService:
    return UserService(db)


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(
    user_data: UserCreate,
    service: UserService = Depends(get_user_service),
):
    existing_username = await service.get_user_by_username(user_data.username)
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )

    existing_email = await service.get_user_by_email(user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists",
        )

    user = await service.create_user(user_data)
    access_token = service.create_access_token(
        data={"sub": user.id, "username": user.username}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        },
    }


@router.post("/signin")
async def signin(
    credentials: UserLogin,
    service: UserService = Depends(get_user_service),
):
    user = await service.authenticate_user(credentials.username, credentials.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    access_token = service.create_access_token(
        data={"sub": user.id, "username": user.username}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        },
    }


@router.get("/me")
async def get_current_user(
    authorization: str = Header(...),
    service: UserService = Depends(get_user_service),
):
    try:
        token = authorization.replace("Bearer ", "")
        payload = service._decode_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
            )
        user = await service.get_user_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        }
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
