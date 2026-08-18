import boto3
import logging
from pathlib import Path

from config import BUCKET_NAME, RAW_PREFIX, DATASETS


# --------------------------------------------------
# Logging configuration
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_ROOT / "data"


# --------------------------------------------------
# S3 client
# --------------------------------------------------

s3_client = boto3.client("s3")


# --------------------------------------------------
# Upload function
# --------------------------------------------------

def upload_file(local_file: Path, s3_key: str):

    try:

        logger.info(f"Uploading: {local_file}")

        s3_client.upload_file(
            str(local_file),
            BUCKET_NAME,
            s3_key
        )

        logger.info(
            f"Successfully uploaded to s3://{BUCKET_NAME}/{s3_key}"
        )

        return True

    except Exception as error:

        logger.error(
            f"Failed to upload {local_file}: {error}"
        )

        return False


# --------------------------------------------------
# Main ingestion process
# --------------------------------------------------

def main():

    logger.info("========== INGESTION STARTED ==========")

    successful_uploads = 0
    failed_uploads = 0

    for dataset_name, filename in DATASETS.items():

        local_file = DATA_FOLDER / filename

        s3_key = f"{RAW_PREFIX}/{dataset_name}/{filename}"

        if not local_file.exists():

            logger.error(
                f"File not found: {local_file}"
            )

            failed_uploads += 1
            continue

        if upload_file(local_file, s3_key):
            successful_uploads += 1
        else:
            failed_uploads += 1

    logger.info(
        f"Ingestion completed. "
        f"Successful: {successful_uploads}, "
        f"Failed: {failed_uploads}"
    )

    logger.info("========== INGESTION FINISHED ==========")


if __name__ == "__main__":
    main()