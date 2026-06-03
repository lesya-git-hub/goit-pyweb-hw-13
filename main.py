from datetime import date, timedelta

from fastapi import FastAPI, Depends, HTTPException, status, Request, UploadFile, File
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler

from cloudinary_service import upload_avatar

import crud
import schemas
from database import engine, Base, get_db
from models import Contact, User

from email_service import send_verification_email
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

Base.metadata.create_all(engine)

from auth import (
    verify_password,
    create_access_token,
    create_refresh_token,
    create_email_token,
    decode_email_token,
    SECRET_KEY,
    ALGORITHM,
)

@app.get("/")
def root():
    return {"message": "Contacts API"}

@app.post(
    "/signup",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = crud.get_user_by_email(db, user.email)

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )

    new_user = crud.create_user(db, user)

    token = create_email_token({"sub": new_user.email})

    await send_verification_email(
        new_user.email,
        new_user.email,
        token
    )

    return new_user

@app.get("/auth/confirmed_email/{token}")
def confirmed_email(token: str, db: Session = Depends(get_db)):
    email = decode_email_token(token)
    user = crud.get_user_by_email(db, email)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if user.confirmed:
        return {"message": "Your email is already confirmed"}

    crud.confirm_email(db, email)

    return {"message": "Email confirmed successfully"}

@app.post("/login", response_model=schemas.Token)
def login(
    user_data: schemas.UserLogin,
    db: Session = Depends(get_db)
):
    user = crud.get_user_by_email(
        db,
        user_data.email
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not verify_password(
        user_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        {"sub": user.email}
    )

    refresh_token = create_refresh_token(
        {"sub": user.email}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        email: str = payload.get("sub")

        if email is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = crud.get_user_by_email(db, email)

    if user is None:
        raise credentials_exception

    return user

@app.patch("/users/avatar", response_model=schemas.UserResponse)
async def update_user_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    avatar_url = upload_avatar(file, current_user.id)

    return crud.update_avatar(
        db,
        current_user,
        avatar_url
    )

@app.post("/contacts/", response_model=schemas.ContactResponse, status_code=201)
@limiter.limit("5/minute")
def create_contact(
    request: Request,
    contact: schemas.ContactCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return crud.create_contact(db, contact, current_user.id)

@app.get("/contacts/", response_model=list[schemas.ContactResponse])
def get_contacts_route(
    skip: int = 0,
    limit: int = 100,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return crud.get_contacts(
    db=db,
    user_id=current_user.id,
    skip=skip,
    limit=limit,
    first_name=first_name,
    last_name=last_name,
    email=email,
)

@app.get(
    "/contacts/birthdays/next-week",
    response_model=list[schemas.ContactResponse]
)
def upcoming_birthdays(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    today = date.today()
    next_week = today + timedelta(days=7)

    contacts = (
        db.query(Contact)
        .filter(Contact.owner_id == current_user.id)
        .all()
    )

    upcoming = []

    for contact in contacts:
        birthday_this_year = contact.birthday.replace(year=today.year)

        if today <= birthday_this_year <= next_week:
            upcoming.append(contact)

    return upcoming


@app.get("/contacts/{contact_id}", response_model=schemas.ContactResponse)
def get_contact(contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    contact = crud.get_contact(db, contact_id, current_user.id)

    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")

    return contact


@app.put("/contacts/{contact_id}", response_model=schemas.ContactResponse)
def update_contact(
    contact_id: int,
    contact_data: schemas.ContactUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)

):
    contact = crud.update_contact(db, contact_id, contact_data, current_user.id)

    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")

    return contact


@app.delete("/contacts/{contact_id}", response_model=schemas.ContactResponse)
def delete_contact(contact_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    contact = crud.delete_contact(db, contact_id, current_user.id)

    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")

    return contact