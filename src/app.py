import json
import boto3
# import requests
import pandas as pd
import io

def lambda_handler(event, context):
    s3 = event['Records'][0]['s3']
    bucket_name = s3['bucket']['name']
    file_name = s3['object']['key']

    s3 = boto3.client("s3")
    # Read Data
    response = s3.get_object(Bucket=bucket_name, Key=file_name)
    file_stream = response["Body"].read()

    # 3️⃣ Read CSV using pandas
    df = pd.read_csv(io.BytesIO(file_stream))

    # Transformation
    df_cleaned = df.dropna()

    # Convert DataFrame back to CSV (in memory)
    csv_buffer = io.StringIO()
    df_cleaned.to_csv(csv_buffer, index=False)

    # Upload the data
    s3.put_object(
        Bucket=bucket_name,
        Key=file_name.replace('.csv', '-cleaned.csv'),
        Body=csv_buffer.getvalue().encode("utf-8"),
        ContentType="text/csv"
    )

    print(s3)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "hello world",
            # "location": ip.text.replace("\n", "")
        }),
    }
