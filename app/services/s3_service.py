
import os
import uuid

import boto3
from flask import current_app
from werkzeug.utils import secure_filename


def get_s3_client():
    """Create an S3 client using the AWS credential provider chain."""
    return boto3.client(
        "s3",
        region_name=current_app.config["AWS_REGION"]
    )


def upload_file(file, post_id):
    """Upload a file to a private S3 object and return its metadata."""

    bucket = current_app.config.get("S3_BUCKET_NAME")

    if not bucket:
        raise ValueError("S3_BUCKET_NAME is not configured.")

    original_name = secure_filename(file.filename or "")

    if not original_name:
        raise ValueError("Invalid filename.")

    original_name = original_name[:120]

    extension = os.path.splitext(original_name)[1].lower()

    allowed_extensions = {
        ".pdf", ".doc", ".docx", ".ppt", ".pptx",
        ".txt", ".zip"
    }

    if extension not in allowed_extensions:
        raise ValueError("This file type is not allowed.")

    file.stream.seek(0, os.SEEK_END)
    file_size = file.stream.tell()
    file.stream.seek(0)

    if file_size == 0:
        raise ValueError("Empty files cannot be uploaded.")

    if file_size > 16 * 1024 * 1024:
        raise ValueError("File size must not exceed 16 MB.")

    object_key = (
        f"posts/{post_id}/{uuid.uuid4().hex}_{original_name}"
    )

    content_type = file.mimetype or "application/octet-stream"

    get_s3_client().upload_fileobj(
        file.stream,
        bucket,
        object_key,
        ExtraArgs={
            "ContentType": content_type,
            "ServerSideEncryption": "AES256"
        }
    )

    return {
        "original_filename": original_name,
        "s3_key": object_key,
        "content_type": content_type,
        "file_size": file_size
    }


def generate_download_url(s3_key):
    """Generate a temporary download URL for a private object."""

    bucket = current_app.config.get("S3_BUCKET_NAME")

    if not bucket:
        raise ValueError("S3_BUCKET_NAME is not configured.")

    return get_s3_client().generate_presigned_url(
        "get_object",
        Params={
            "Bucket": bucket,
            "Key": s3_key,
            "ResponseContentDisposition": "attachment"
        },
        ExpiresIn=300
    )


def delete_file(s3_key):
    """Delete an object from S3."""

    bucket = current_app.config.get("S3_BUCKET_NAME")

    if not bucket:
        raise ValueError("S3_BUCKET_NAME is not configured.")

    get_s3_client().delete_object(
        Bucket=bucket,
        Key=s3_key
    )
