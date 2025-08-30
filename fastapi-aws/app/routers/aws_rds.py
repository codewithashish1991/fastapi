from botocore.exceptions import ClientError
from fastapi import APIRouter, Path, status, Depends, HTTPException
from typing import Annotated
from dotenv import load_dotenv
import os

from app.aws_client import get_aws_client
from app.routers.users import router as UserRouter
from app.routers.products import router as ProductRouter
from app.models.db import init_db

AWS_RDS_IDENTIFIER = os.getenv("AWS_RDS_IDENTIFIER", "mydbinstance")
AWS_RDS_ENGINE = os.getenv("AWS_RDS_ENGINE", "postgres")
AWS_RDS_USERNAME = os.getenv("AWS_RDS_USERNAME", "admin")
AWS_RDS_PASSWORD = os.getenv("AWS_RDS_PASSWORD", "password123!")
AWS_RDS_DBNAME = os.getenv("AWS_RDS_DBNAME", "myappdb")

router = APIRouter(
    prefix="/rds"
)

router.include_router(UserRouter)
router.include_router(ProductRouter)

@router.post("/initdb")
def initialize_db():
    engine = init_db()
    return {"message": "Database initialized", "engine": str(engine)}

@router.post("/create_instance")
def create_instance():
    rds_client = get_aws_client("rds")
    try:
        response = rds_client.create_db_instance(
            DBInstanceIdentifier = AWS_RDS_IDENTIFIER,
            AllocatedStorage=20,
            DBInstanceClass ="db.t3.micro",
            Engine=AWS_RDS_ENGINE,
            MasterUsername=AWS_RDS_USERNAME,
            MasterUserPassword=AWS_RDS_PASSWORD,
            DBName=AWS_RDS_DBNAME,
            PubliclyAccessible=True,
            VpcSecurityGroupIds=[
                "sg-06eb94a971ab5e7ef"  # ✅ replace with your new SG ID
            ]
        )

        return {"message": "RDS instance creation initiated", "response": response}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
