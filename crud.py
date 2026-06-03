from sqlalchemy.orm import Session
from auth import get_password_hash

import models
import schemas


def create_contact(db: Session, contact: schemas.ContactCreate, user_id: int):
    db_contact = models.Contact(
        **contact.model_dump(),
        owner_id=user_id
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def get_contacts(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
):
    query = db.query(models.Contact).filter(models.Contact.owner_id == user_id)

    if first_name:
        query = query.filter(models.Contact.first_name.ilike(f"%{first_name}%"))

    if last_name:
        query = query.filter(models.Contact.last_name.ilike(f"%{last_name}%"))

    if email:
        query = query.filter(models.Contact.email.ilike(f"%{email}%"))

    return query.offset(skip).limit(limit).all()


def get_contact(db: Session, contact_id: int, user_id: int):
    return (
        db.query(models.Contact)
        .filter(
            models.Contact.id == contact_id,
            models.Contact.owner_id == user_id
        )
        .first()
    )


def update_contact(
    db: Session,
    contact_id: int,
    contact_data: schemas.ContactUpdate,
    user_id: int
):
    contact = get_contact(db, contact_id, user_id)

    if contact:
        for key, value in contact_data.model_dump().items():
            setattr(contact, key, value)

        db.commit()
        db.refresh(contact)

    return contact


def delete_contact(db: Session, contact_id: int, user_id: int):
    contact = get_contact(db, contact_id, user_id)

    if contact:
        db.delete(contact)
        db.commit()

    return contact

def get_user_by_email(db: Session, email: str):
    return (
        db.query(models.User)
        .filter(models.User.email == email)
        .first()
    )

def update_avatar(db: Session, user: models.User, avatar_url: str):
    user.avatar = avatar_url
    db.commit()
    db.refresh(user)

    return user

def confirm_email(db: Session, email: str):
    user = get_user_by_email(db, email)

    if user:
        user.confirmed = True
        db.commit()


def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)

    db_user = models.User(
        email=user.email,
        hashed_password=hashed_password
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user