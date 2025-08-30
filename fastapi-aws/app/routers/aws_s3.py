from fastapi import APIRouter, Path, Query, UploadFile, File, Depends, status, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from typing import Annotated
from botocore.exceptions import ClientError
from starlette.exceptions import HTTPException
from app.aws_client import get_aws_client

BUCKET_NAME = "ashish-bucket-234565"

router = APIRouter(prefix="/s3")
template = Jinja2Templates("app/templates")


# Dependency to validate bucket exists
def check_bucket(bucket_name: str) -> str:
    s3_client = get_aws_client("s3")
    try:
        s3_client.head_bucket(Bucket=bucket_name)
        return bucket_name
    except ClientError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bucket {bucket_name} does not exist."
        )


# Create bucket endpoint
@router.get("/create_bucket/{bucket_name}")
async def create_bucket(bucket_name: Annotated[str, Path(max_length=25, min_length=3)]):
    s3_client = get_aws_client("s3")
    try:
        # Check if bucket already exists
        s3_client.head_bucket(Bucket=bucket_name)
        return {"message": f"Bucket '{bucket_name}' already exists"}
    except ClientError:
        # Create bucket
        s3_client.create_bucket(
            Bucket=bucket_name,
            CreateBucketConfiguration={"LocationConstraint": s3_client.meta.region_name}
        )
        return {"message": "Bucket created successfully", "bucket_name": bucket_name}


# Delete bucket endpoint
@router.delete("/delete_bucket/{bucket_name}")
async def delete_bucket(bucket_name: str = Depends(check_bucket)):
    s3_client = get_aws_client("s3")
    try:
        s3_client.delete_bucket(Bucket=bucket_name)
        return {"message": "Bucket deleted successfully", "bucket_name": bucket_name}
    except ClientError as e:
        return {"error": str(e)}


# Upload file endpoint
@router.post("/upload_file/{bucket_name}")
async def upload_file(
    bucket_name: str = Depends(check_bucket),
    file: Annotated[UploadFile | None, File()] = None
):
    s3_client = get_aws_client("s3")
    try:
        if file is None:
            return {"error": "No file provided"}
        s3_client.upload_fileobj(file.file, bucket_name, file.filename)
        return {"message": "File uploaded successfully"}
    except ClientError as e:
        return {"error": str(e)}


# Delete file endpoint
@router.delete("/delete_file/{bucket_name}/{file_name}")
async def delete_file(bucket_name: str = Depends(check_bucket), file_name: str | None = None):
    s3_client = get_aws_client("s3")
    try:
        s3_client.delete_object(Bucket=bucket_name, Key=file_name)
        return {"message": "File deleted successfully", "bucket_name": bucket_name, "file_name": file_name}
    except ClientError as e:
        return {"error": str(e)}


# List files endpoint
@router.get("/list_files/{bucket_name}", response_class=HTMLResponse, response_model=None)
async def get_list(request: Request, bucket_name: str = Depends(check_bucket)):
    s3_client = get_aws_client("s3")
    try:
        response = s3_client.list_objects_v2(Bucket=bucket_name)
        files = []
        if "Contents" in response:
            for obj in response["Contents"]:
                files.append({
                    "name": obj["Key"],
                    "url": f"https://{bucket_name}.s3.{s3_client.meta.region_name}.amazonaws.com/{obj['Key']}"
                })

        return template.TemplateResponse(
            "files.html",
            {"request": request, "bucket_name": bucket_name, "files": files}
        )
    except ClientError as e:
        return template.TemplateResponse(
            "files.html",
            {"request": request, "bucket_name": bucket_name, "files": [], "error": str(e)}
        )