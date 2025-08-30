import os
from app.aws_client import get_aws_client
from botocore.exceptions import ClientError

AWS_TEACHER_TABLE = os.getenv("AWS_TEACHER_TABLE", "TeacherTable")
AWS_STUDENT_TABLE = os.getenv("AWS_STUDENT_TABLE", "StudentTable")


def create_student_table():
    """Create Student table with student_id as PK and teacher_id as GSI"""
    dynamodb = get_aws_client("dynamodb")
    try:
        response = dynamodb.create_table(
            TableName=AWS_STUDENT_TABLE,
            KeySchema=[{"AttributeName": "student_id", "KeyType": "HASH"}],  # Partition Key
            AttributeDefinitions=[
                {"AttributeName": "student_id", "AttributeType": "N"},  # Numeric
                {"AttributeName": "teacher_id", "AttributeType": "N"}   # Numeric, used for GSI
            ],
            GlobalSecondaryIndexes=[
                {
                    "IndexName": "TeacherIndex",
                    "KeySchema": [{"AttributeName": "teacher_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
            BillingMode="PAY_PER_REQUEST"  # ✅ No ProvisionedThroughput needed
        )
        dynamodb.get_waiter("table_exists").wait(TableName=AWS_STUDENT_TABLE)
        return {"message": f"{AWS_STUDENT_TABLE} created", "table": response}
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceInUseException":
            return {"message": f"Table {AWS_STUDENT_TABLE} already exists"}
        raise

def create_teacher_table():
    """Create Teacher table with teacher_id as numeric primary key"""
    dynamodb = get_aws_client("dynamodb")
    try:
        response = dynamodb.create_table(
            TableName=AWS_TEACHER_TABLE,
            KeySchema=[{"AttributeName": "teacher_id", "KeyType": "HASH"}],  # Partition Key
            AttributeDefinitions=[{"AttributeName": "teacher_id", "AttributeType": "N"}],  # Numeric
            BillingMode="PAY_PER_REQUEST"  # ✅ no ProvisionedThroughput
        )
        dynamodb.get_waiter("table_exists").wait(TableName=AWS_TEACHER_TABLE)
        return {"message": f"{AWS_TEACHER_TABLE} created", "table": response}
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceInUseException":
            return {"message": f"Table {AWS_TEACHER_TABLE} already exists"}
        raise
