import boto3
from dotenv import  load_dotenv
import os
load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")

def get_aws_client(service_name:str)->boto3.client:
    return boto3.client(
        service_name,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key = AWS_SECRET_ACCESS_KEY,
        region_name=AWS_REGION
    )

def debug_credentials():
    return {
        "access_key": AWS_ACCESS_KEY_ID,
        "region": AWS_REGION,
        "aws_secret_access_key": AWS_SECRET_ACCESS_KEY
    }