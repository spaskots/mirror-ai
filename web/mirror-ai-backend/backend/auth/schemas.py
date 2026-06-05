from pydantic import BaseModel, EmailStr, constr

PasswordStr = constr(min_length=6, max_length=72)


# BASE
class UserBase(BaseModel):
    email: EmailStr


# REGISTER
class UserCreate(UserBase):
    password: PasswordStr


# LOGIN
class UserLogin(UserBase):
    password: PasswordStr


# OUTPUT USER
class UserOut(UserBase):
    id: int

    class Config:
        orm_mode = True


# AUTH TOKEN (za login/register)
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
