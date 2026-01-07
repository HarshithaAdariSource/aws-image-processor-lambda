import json
import boto3
from PIL import Image, ImageOps
import os
import tempfile

s3 = boto3.client('s3')

OUTPUT_BUCKET = "color-output-ccproject"

def lambda_handler(event, context):

    record = event['Records'][0]
    input_bucket = record['s3']['bucket']['name']
    input_key = record['s3']['object']['key']

    print(f"Received file: s3://{input_bucket}/{input_key}")

    with tempfile.TemporaryDirectory() as tmpdir:

        download_path = os.path.join(tmpdir, "input_image")
        upload_path = os.path.join(tmpdir, "bw_image.png")

        s3.download_file(input_bucket, input_key, download_path)

        img = Image.open(download_path)

        bw = ImageOps.grayscale(img)
        bw = ImageOps.autocontrast(bw)

        bw.save(upload_path, format="PNG")

        output_key = f"bw_{os.path.basename(input_key)}"
        s3.upload_file(upload_path, OUTPUT_BUCKET, output_key)
        
        print(f"Saved grayscale to s3://{OUTPUT_BUCKET}/{output_key}")

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Color → Black & White conversion complete.",
            "input": f"s3://{input_bucket}/{input_key}",
            "output": f"s3://{OUTPUT_BUCKET}/{output_key}"
        })
    }
