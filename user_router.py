from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, status, Depends
import schemas, service, auth
from database import get_db

router = APIRouter(prefix="/auth",tags=["auth"])


@router.post("/register", status_code= status.HTTP_201_CREATED)
def register_user(request: schemas.RegisterRequest, db: Session = Depends(get_db)):
    existing = service.get_user_by_email(db=db, email=request.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Email already registered")
    service.create_user(db=db, request=request)
    return {"message": "User registered successfully!"}

@router.post("/login", status_code= status.HTTP_200_OK)
def login(request: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = service.get_user_by_email(db=db, email=request.email)
    if not user or not auth.verify_password(request.password,user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid Credentials")
    token = auth.create_access_token({"sub": user.email})
    return schemas.TokenResponse(access_token=token, token_type="bearer")