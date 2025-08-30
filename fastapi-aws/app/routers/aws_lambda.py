from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, FastAPI
import os
from botocore.exceptions import ClientError

from app.aws_client import get_aws_client
from app.models.lambda_model import EmailModel

load_dotenv()

LAMBDA_EMAIL_FUNCTION_NAME = os.getenv("LAMBDA_EMAIL_FUNCTION_NAME", "sendTestEmailToSubscriber")

router = APIRouter(prefix="/lambda")

@router.post("/send_email")
async def send_email(email_req: EmailModel):
    try:
        lambda_client = get_aws_client("lambda")
        res = lambda_client.invoke(
            FunctionName = LAMBDA_EMAIL_FUNCTION_NAME,
            InvocationType = "RequestResponse",
            Payload = str.encode(email_req.json())
        )

        payload = res["Payload"].read().decode("utf-8")
        return {"status": "invoked", "lambda_response": payload}
    except ClientError as e:
        return { "Error" : str(e) }
