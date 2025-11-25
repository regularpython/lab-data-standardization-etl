import json
import uuid
from src.services.s3_s3_service import S3S3CsvFileService


def lambda_handler(event, context):
    s3 = event['Records'][0]['s3']
    bucket_name = s3['bucket']['name']
    file_name = s3['object']['key']
    request_id = str(uuid.uuid4())
    csv = S3S3CsvFileService(bucket_name, file_name, request_id)
    csv.read()
    csv.transform()
    csv.load()

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "hello world",
            # "location": ip.text.replace("\n", "")
        }),
    }
