# GoIT Python Web Homework 13

## Overview

This project extends the Contacts API developed in previous assignments by adding authentication improvements, email verification, rate limiting, avatar management, environment variable configuration, and Docker support.

## Features

### Authentication & Security

* JWT Authentication (Access and Refresh Tokens)
* Email Verification for newly registered users
* Password hashing with secure storage
* Protected routes using authenticated users
* Rate limiting for API endpoints using SlowAPI

### Contact Management

* Create contacts
* Read contacts
* Update contacts
* Delete contacts
* Search contacts
* Upcoming birthdays endpoint

### User Management

* User registration
* User login
* Email confirmation
* Avatar upload and update

### Cloudinary Integration

* Upload user avatars to Cloudinary
* Store avatar URLs in the database
* Automatic avatar updates

### Email Service

* Email verification using Gmail SMTP
* Confirmation links generated with JWT tokens

### Environment Variables

Sensitive settings are stored in a `.env` file:

* Database credentials
* JWT secret keys
* Gmail SMTP credentials
* Cloudinary credentials

### Docker Support

The application includes Docker Compose configuration for PostgreSQL.

---

## Technologies Used

* Python 3
* FastAPI
* SQLAlchemy
* PostgreSQL
* Alembic
* JWT Authentication
* FastAPI Mail
* Cloudinary
* SlowAPI
* Docker Compose
* Pydantic

---

## Installation

### Clone Repository

```bash
git clone <repository_url>
cd goit-pyweb-hw-13
```

### Create Virtual Environment

```bash
python -m venv .venv
```

Activate environment:

```bash
# Windows
.venv\Scripts\activate

# Linux / Mac
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=postgresql+psycopg2://postgres:567234@localhost:5435/postgres

SECRET_KEY=your_secret_key
ALGORITHM=HS256

MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_gmail_app_password
MAIL_FROM=your_email@gmail.com

CLOUDINARY_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

---

## Database Migration

Run migrations:

```bash
alembic upgrade head
```

---

## Running PostgreSQL with Docker

Start PostgreSQL container:

```bash
docker compose up
```

Stop container:

```bash
docker compose down
```

---

## Running the Application

```bash
uvicorn main:app --reload
```

Application:

```text
http://127.0.0.1:8000
```

Swagger Documentation:

```text
http://127.0.0.1:8000/docs
```

---

## Implemented Homework Requirements

### Mandatory Requirements

* Email verification for registered users
* Request rate limiting
* CORS support
* Avatar upload using Cloudinary
* Environment variables stored in `.env`
* Docker Compose support

### Additional Functionality

* JWT Authentication
* Refresh Tokens
* Contact CRUD operations
* Birthday reminders
* Search functionality

---

## Author

Lesya Sakhnovska

GoIT – Python Web Development


