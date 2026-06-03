import os

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True,
)


def upload_avatar(file, user_id: int):
    result = cloudinary.uploader.upload(
        file.file,
        folder="avatars",
        public_id=f"user_{user_id}",
        overwrite=True,
    )

    return result["secure_url"]