from fastapi import FastAPI, APIRouter

from .routers import aws_s3, aws_rds, aws_dynamodb, aws_lambda

app = FastAPI()

aws_main_router = APIRouter(
    prefix="/aws",
    tags=["AWS"]
)

aws_main_router.include_router(aws_s3.router)
aws_main_router.include_router(aws_rds.router)
aws_main_router.include_router(aws_dynamodb.router)
aws_main_router.include_router(aws_lambda.router)

app.include_router(aws_main_router)

@app.get("/")
async def root() -> dict:
    return {"message": "your api is alive"}
