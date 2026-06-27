from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.models.user import User

from app.schemas.auth import RegisterRequest, LoginRequest

from app.utils.password import hash_password, verify_password

from app.utils.jwt import create_access_token


class AuthService:

    @staticmethod
    def register(
            db: Session,
            request: RegisterRequest
    ):

        user = db.query(User).filter(
            User.email == request.email
        ).first()

        if user:

            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

        user = User(
            nama=request.nama,
            email=request.email,
            password=hash_password(request.password)
        )

        db.add(user)

        db.commit()

        db.refresh(user)

        return user

    @staticmethod
    def login(
            db: Session,
            request: LoginRequest
    ):

        user = db.query(User).filter(
            User.email == request.email
        ).first()

        if user is None:

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        if not verify_password(
                request.password,
                user.password
        ):

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        token = create_access_token(
            {
                "sub": str(user.id),
                "email": user.email
            }
        )

        return {
            "message": "Login successful",
            "access_token": token,
            "token_type": "Bearer"
        }