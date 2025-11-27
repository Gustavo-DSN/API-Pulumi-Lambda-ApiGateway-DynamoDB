import json
import os
import uuid
import datetime
import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.getenv("TABLE_NAME", "")


def build_response(status_code: int, body: dict):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }


def lambda_handler(event, context):
    if not TABLE_NAME:
        return build_response(500, {"error": "TABLE_NAME não configurada na Lambda"})

    table = dynamodb.Table(TABLE_NAME)

    try:
        raw_body = event.get("body")
        if not raw_body:
            return build_response(400, {"error": "Corpo da requisição vazio"})

        try:
            data = json.loads(raw_body)
        except json.JSONDecodeError:
            return build_response(400, {"error": "JSON inválido no corpo da requisição"})

        name = data.get("name")
        email = data.get("email")

        if not name or not email:
            return build_response(400, {
                "error": "Campos obrigatórios faltando",
                "required_fields": ["name", "email"]
            })

        item_id = str(uuid.uuid4())
        now_iso = datetime.datetime.utcnow().isoformat() + "Z"

        item = {
            "id": item_id,
            "name": name,
            "email": email,
            "created_at": now_iso,
        }

        table.put_item(Item=item)

        return build_response(201, {
            "message": "Item criado com sucesso",
            "id": item_id
        })

    except ClientError as e:
      
        return build_response(500, {
            "error": "Erro ao salvar no DynamoDB",
            "aws_error": e.response["Error"]["Message"]
        })
    except Exception as e:
        
        return build_response(500, {
            "error": "Erro interno inesperado",
            "details": str(e)
        })
