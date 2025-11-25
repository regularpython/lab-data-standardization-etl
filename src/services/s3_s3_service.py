import boto3
import pandas as pd
import io


from datetime import datetime

from src.utils.log_utils import logger


class S3S3CsvFileService:

    def __init__(self, bucket_name, file_name, request_id):
        self.bucket_name = bucket_name
        self.file_name = file_name
        self.s3 = boto3.client("s3")
        self.df = pd.DataFrame()

        # Unique Request ID for full tracking
        self.request_id = request_id

        logger.info(
            f"[{self.request_id}] Initialized S3S3CsvFileService | bucket='{bucket_name}', file='{file_name}'"
        )

    def read(self):
        logger.info(f"[{self.request_id}] Starting READ operation")

        try:
            logger.info(f"[{self.request_id}] Fetching S3 object: {self.bucket_name}/{self.file_name}")

            response = self.s3.get_object(Bucket=self.bucket_name, Key=self.file_name)
            file_stream = response["Body"].read()

            logger.info(f"[{self.request_id}] Successfully fetched object from S3")
            logger.debug(f"[{self.request_id}] Metadata: {response.get('Metadata', {})}")

            self.df = pd.read_csv(io.BytesIO(file_stream))

            logger.info(
                f"[{self.request_id}] DataFrame loaded with {len(self.df)} rows"
            )

        except Exception as e:
            logger.error(f"[{self.request_id}] Error in READ step: {str(e)}")
            raise

    def transform(self):
        logger.info(f"[{self.request_id}] Starting TRANSFORM operation")

        try:
            before_count = len(self.df)
            self.df = self.df.dropna()
            after_count = len(self.df)

            logger.info(
                f"[{self.request_id}] Dropped {before_count - after_count} NA rows"
            )

            self.df["modified_date"] = datetime.today().strftime("%Y-%m-%d")

            logger.info(
                f"[{self.request_id}] Added 'modified_date' column"
            )

        except Exception as e:
            logger.error(f"[{self.request_id}] Error in TRANSFORM step: {str(e)}")
            raise

    def load(self):
        logger.info(f"[{self.request_id}] Starting LOAD operation")

        try:
            csv_buffer = io.StringIO()
            self.df.to_csv(csv_buffer, index=False)

            self.file_name = self.file_name.split('/')[-1]
            output_file = self.file_name.replace(".csv", "-cleaned.csv")

            self.s3.put_object(
                Bucket=self.bucket_name,
                Key='derived_zone/'+output_file,
                Body=csv_buffer.getvalue().encode("utf-8"),
                ContentType="text/csv",
            )

            logger.info(
                f"[{self.request_id}] Successfully uploaded cleaned CSV to S3 -> {output_file}"
            )
            logger.debug(
                f"[{self.request_id}] Final row count: {len(self.df)}"
            )

        except Exception as e:
            logger.error(f"[{self.request_id}] Error in LOAD step: {str(e)}")
            raise
