import boto3
import json
import urllib.parse
import time
from decimal import Decimal

# AWS clients
rekognition = boto3.client('rekognition', region_name='ap-south-1')
dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('ImageLabels')


# 🔥 Helper: Convert all floats to Decimal (recursive)
def convert_floats_to_decimal(obj):
    if isinstance(obj, list):
        return [convert_floats_to_decimal(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: convert_floats_to_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, float):
        return Decimal(str(obj))
    else:
        return obj


def lambda_handler(event, context):
    try:
        print("🔥 EVENT RECEIVED")

        # Extract S3 info
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(
            event['Records'][0]['s3']['object']['key']
        )

        print(f"Bucket: {bucket}")
        print(f"Key: {key}")

        # Call Rekognition
        response = rekognition.detect_labels(
            Image={
                'S3Object': {
                    'Bucket': bucket,
                    'Name': key
                }
            },
            MaxLabels=10,
            MinConfidence=70
        )

        # Extract labels (raw)
        labels = [
            {
                "name": label['Name'],
                "confidence": label['Confidence']
            }
            for label in response['Labels']
        ]

        # 🔥 Convert floats → Decimal (IMPORTANT)
        labels = convert_floats_to_decimal(labels)

        print("Labels extracted successfully")

        # Store in DynamoDB
        db_response = table.put_item(
            Item={
                "image_id": key,
                "s3_url": f"https://{bucket}.s3.amazonaws.com/{key}",
                "labels": labels,
                "timestamp": Decimal(str(time.time()))
            }
        )

        print("✅ Stored in DynamoDB")

        return {
            "statusCode": 200,
            "body": json.dumps({
                "image": key,
                "message": "Processed successfully"
            })
        }

    except Exception as e:
        print("❌ ERROR:", str(e))
        raise e