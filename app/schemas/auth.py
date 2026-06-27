from pydantic import BaseModel, EmailStr


class RegisterRequest(BaseModel):

    nama: str

    email: EmailStr

    password: str


class LoginRequest(BaseModel):

    email: EmailStr

    password: str


class UserResponse(BaseModel):

    id: int

    nama: str

    email: EmailStr

    class Config:

        from_attributes = True


class TokenResponse(BaseModel):

    message: str

    access_token: str

    token_type: str