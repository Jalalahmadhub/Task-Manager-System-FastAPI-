# app/routes/auth_router.py

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.user import User
from app.schemas.user_schema import LoginRequest, ForgetPassword, ResetPassword
from app.utils.auth_utils import create_access_token, verify_password, hash_password
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from random import randint
import os
from dotenv import load_dotenv

load_dotenv()

# Email config
conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_FROM=os.getenv("MAIL_FROM"),
    MAIL_PORT=int(os.getenv("MAIL_PORT")),
    MAIL_SERVER=os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS=os.getenv("MAIL_STARTTLS") == "True",
    MAIL_SSL_TLS=os.getenv("MAIL_SSL_TLS") == "True",
    USE_CREDENTIALS=True,
)

router = APIRouter()


# LOGIN USER
@router.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == form_data.username).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    user_roles = [ur.role.name for ur in user.roles]

    token = create_access_token({
        "sub": user.username,
        "id": user.id,
        "roles": user_roles
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "roles": user_roles
    }


# FORGET PASSWORD
@router.post("/forget-password")
async def forget_password(data: ForgetPassword, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User with this email not found")

    code = str(randint(100000, 999999))
    user.reset_code = code
    db.commit()

    message = MessageSchema(
        subject="Password Reset Code",
        recipients=[data.email],
        body=f"Your password reset code is: {code}\nIt expires in 10 minutes.",
        subtype="plain"
    )

    fm = FastMail(conf)
    await fm.send_message(message)

    return {"message": "Reset code sent to your email"}


# RESET PASSWORD
@router.post("/reset-password")
def reset_password(data: ResetPassword, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()

    if not user or user.reset_code != data.code:
        raise HTTPException(status_code=400, detail="Invalid or expired reset code")

    user.password = hash_password(data.NewPassword)
    user.reset_code = None
    db.commit()

    return {"message": "Password reset successful"}