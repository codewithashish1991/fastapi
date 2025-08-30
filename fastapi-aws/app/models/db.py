from sqlmodel import SQLModel, create_engine, Session
from botocore.exceptions import ClientError
from app.aws_client import get_aws_client
import os
import boto3

AWS_RDS_IDENTIFIER = os.getenv("AWS_RDS_IDENTIFIER", "mydbinstance")
AWS_RDS_USERNAME = os.getenv("AWS_RDS_USERNAME", "dbadmin")
AWS_RDS_PASSWORD = os.getenv("AWS_RDS_PASSWORD", "YourStrongPassword123!")
AWS_RDS_PORT = os.getenv("AWS_RDS_PORT", "5432")
AWS_RDS_DBNAME = os.getenv("AWS_RDS_DBNAME", "myappdb")

def get_rds_endpoint():
    rds = get_aws_client("rds")
    try:
        resp = rds.describe_db_instances(DBInstanceIdentifier=AWS_RDS_IDENTIFIER)
        return resp["DBInstances"][0]["Endpoint"]["Address"]
    except ClientError as e:
        print(f"⚠️ Could not fetch RDS endpoint: {e}")
        return None


def get_engine():
    try:
        endpoint = get_rds_endpoint()
        if not endpoint:  # safety check
            raise ValueError("No RDS endpoint found")
        DB_URL = f"postgresql+psycopg2://{AWS_RDS_USERNAME}:{AWS_RDS_PASSWORD}@{endpoint}:{AWS_RDS_PORT}/{AWS_RDS_DBNAME}"
        print("✅ Using RDS:", DB_URL)
    except (ClientError, Exception) as e:
        print(f"⚠️ Could not fetch RDS endpoint ({e}), falling back to local SQLite")
        DB_URL = "sqlite:///local.db"
        print("✅ Using local SQLite DB:", DB_URL)

    return create_engine(DB_URL, echo=True)

def init_db():
    engine = get_engine()
    SQLModel.metadata.create_all(engine)

def get_session():
    engine = get_engine()
    with Session(engine) as session:
        yield session