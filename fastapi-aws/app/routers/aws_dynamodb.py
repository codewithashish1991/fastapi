# app/routers/school.py
from fastapi import APIRouter, HTTPException
from botocore.exceptions import ClientError
from app.models.dynamo_db import (
    create_teacher_table,
    create_student_table,
    AWS_TEACHER_TABLE,
    AWS_STUDENT_TABLE,
)

from app.aws_client import get_aws_client

router = APIRouter(prefix="/school")


# ------------------------------
# Table Management
# ------------------------------
@router.post("/create_tables")
def create_tables():
    """Create TeacherTable and StudentTable"""
    teacher_resp = create_teacher_table()
    student_resp = create_student_table()
    return {"teacher_table": teacher_resp, "student_table": student_resp}


# ------------------------------
# Teacher APIs
# ------------------------------
@router.post("/teacher/{teacher_id}")
def create_teacher(teacher_id: int, name: str):
    client = get_aws_client("dynamodb")
    try:
        client.put_item(
            TableName=AWS_TEACHER_TABLE,
            Item={
                "teacher_id": {"N": str(teacher_id)},
                "name": {"S": name},
                "role": {"S": "teacher"}
            },
            ConditionExpression="attribute_not_exists(teacher_id)"  # Prevent duplicates
        )
        return {"message": f"Teacher {name} created", "teacher_id": teacher_id}
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise HTTPException(status_code=400, detail="Teacher ID already exists")
        raise HTTPException(status_code=500, detail=str(e))


# ------------------------------
# Student APIs
# ------------------------------
@router.post("/student/{student_id}")
def create_student(student_id: int, name: str, teacher_id: int):
    client = get_aws_client("dynamodb")
    try:
        client.put_item(
            TableName=AWS_STUDENT_TABLE,
            Item={
                "student_id": {"N": str(student_id)},
                "teacher_id": {"N": str(teacher_id)},
                "name": {"S": name},
                "role": {"S": "student"}
            },
            ConditionExpression="attribute_not_exists(student_id)"  # Prevent duplicates
        )
        return {"message": f"Student {name} created", "student_id": student_id, "teacher_id": teacher_id}
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise HTTPException(status_code=400, detail="Student ID already exists")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/teacher/{teacher_id}/students")
def get_students_by_teacher(teacher_id: int):
    """Fetch all students under a teacher using GSI on teacher_id"""
    client = get_aws_client("dynamodb")
    try:
        resp = client.query(
            TableName=AWS_STUDENT_TABLE,
            IndexName="TeacherIndex",
            KeyConditionExpression="teacher_id = :tid",
            ExpressionAttributeValues={":tid": {"N": str(teacher_id)}}
        )
        return {"teacher_id": teacher_id, "students": resp.get("Items", [])}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
