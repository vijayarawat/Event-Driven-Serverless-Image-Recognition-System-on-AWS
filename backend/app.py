from flask import jsonify, request, Flask
import boto3
import uuid
import os
import backend.config as config
import json
from backend.db import get_connection
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

dynamodb = boto3.resource('dynamodb', aws_access_key_id=config.AWS_ACCESS_KEY,
                 aws_secret_access_key=config.AWS_SECRET_KEY,
                 region_name=config.AWS_REGION)
table = dynamodb.Table('ImageLabels')

s3= boto3.client('s3',
                 aws_access_key_id=config.AWS_ACCESS_KEY,
                 aws_secret_access_key=config.AWS_SECRET_KEY,
                 region_name=config.AWS_REGION)


from decimal import Decimal

def convert_decimal(obj):
    if isinstance(obj, list):
        return [convert_decimal(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: convert_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, Decimal):
        return float(obj)
    else:
        return obj
    
# rekogntion = boto3.client('rekognition',
#                           aws_access_key_id=config.AWS_ACCESS_KEY,
#                           aws_secret_access_key=config.AWS_SECRET_KEY,
#                           region_name=config.AWS_REGION)    




# def save_image_data(image_id, s3_url, labels):
#     conn = get_connection()
#     cursor = conn.cursor()

#     query = """
#     INSERT INTO imagesData (image_id, s3_url, labels)
#     VALUES (%s, %s, %s)
#     """

#     cursor.execute(query, (
#         image_id,
#         s3_url,
#         json.dumps(labels)   # convert Python list → JSON
#     ))

#     conn.commit()
#     cursor.close()
#     conn.close()


# def get_image_data(image_id):
#     conn = get_connection()
#     cursor = conn.cursor()

#     query = """
#     SELECT image_id, s3_url, labels, timestamp
#     FROM imagesData
#     WHERE image_id = %s
#     """

#     cursor.execute(query, (image_id,))
#     result = cursor.fetchone()

#     cursor.close()
#     conn.close()

#     if result:
#         return {
#             "image_id": result[0],
#             "s3_url": result[1],
#             "labels": result[2],
#             "timestamp": str(result[3])
#         }
#     return None
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['image']

    file_extension = file.filename.split('.')[-1]
    file_name = f"{uuid.uuid4()}.{file_extension}"

    # Only upload to S3
    s3.upload_fileobj(file, config.S3_BUCKET, file_name)

    return jsonify({
        "image_id": file_name,
        "message": "Uploaded. Processing asynchronously."
    })

# @app.route('/upload', methods=['POST'])
# def upload():
#     try:
#         if 'image' not in request.files:
#             return jsonify({"error": "No file provided"}), 400

#         file = request.files['image']

#         # Preserve extension
#         file_extension = file.filename.split('.')[-1]
#         file_name = f"{uuid.uuid4()}.{file_extension}"

#         # Upload to S3
#         s3.upload_fileobj(file, config.S3_BUCKET, file_name)

#         s3_url = f"https://{config.S3_BUCKET}.s3.amazonaws.com/{file_name}"

#         # Rekognition
#         # response = rekogntion.detect_labels(
#         #     Image={
#         #         "S3Object": {
#         #             'Bucket': config.S3_BUCKET,
#         #             'Name': file_name
#         #         }
#         #     },
#         #     MaxLabels=10,
#         #     MinConfidence=70
#         # )

#         # labels = []
#         # for label in response['Labels']:
#         #     labels.append({
#         #         'name': label['Name'],
#         #         'confidence': label['Confidence']
#         #     })

#         # Save to DB
#         # save_image_data(file_name, s3_url, labels)

#         return jsonify({
#             "image_id": file_name,
#             "s3_url": s3_url
#         })

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500
@app.route('/result/<image_id>', methods=['GET'])
def get_result(image_id):
    try:
        response = table.get_item(
            Key={
                "image_id": image_id
            }
        )

        if 'Item' not in response:
            return jsonify({"message": "Processing"}), 202

        item = response['Item']

        # 🔥 Convert Decimal → float
        item = convert_decimal(item)

        return jsonify({
            "image_id": item['image_id'],
            "labels": item['labels'],
            "s3_url": item.get('s3_url', ''),
            "timestamp": item.get('timestamp', '')
        })

    except Exception as e:
        print("ERROR:", str(e))   # VERY IMPORTANT
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)





