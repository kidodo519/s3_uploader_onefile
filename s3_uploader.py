import os
import sys
import boto3
import yaml
from glob import glob
import shutil
import traceback
import chardet


def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def detect_encoding(file_path):
    with open(file_path, "rb") as f:
        result = chardet.detect(f.read())
    return result["encoding"]


def load_config(base_path):
    config_path = os.path.join(base_path, "config.yaml")

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"config.yaml が見つかりません: {config_path}")

    with open(config_path, "r", encoding="utf-8") as fp:
        return yaml.safe_load(fp)


def upload_to_s3(path, bucket, object_name, config):
    s3_client = boto3.client(
        "s3",
        aws_access_key_id=config["s3_info"]["access_key_id"],
        aws_secret_access_key=config["s3_info"]["secret_access_key"],
    )

    try:
        s3_client.upload_file(path, bucket, object_name)
        print(f"Successfully uploaded {os.path.basename(path)} to {bucket}/{object_name}")
    except Exception as e:
        print(f"S3 Upload Error: {e}")
        return False

    return True


def main(path, bucket, file_name, output_dir, config):
    if upload_to_s3(path, bucket, file_name, config):
        print("Upload succeeded.")

        delete_after_upload = config["csv"].get("delete_after_upload", False)

        if delete_after_upload:
            os.remove(path)
            print(f"Deleted uploaded file: {os.path.basename(path)}")
        else:
            os.makedirs(output_dir, exist_ok=True)
            destination_path = os.path.join(output_dir, os.path.basename(path))

            if os.path.exists(destination_path):
                os.remove(destination_path)

            shutil.move(path, destination_path)
            print(f"Moved uploaded file to: {destination_path}")

    else:
        print("Upload failed.")
        msg = traceback.format_exc()
        print(msg)


if __name__ == "__main__":
    base_path = app_dir()

    try:
        config = load_config(base_path)

        input_dir = os.path.join(base_path, config["csv"]["input_directory"])
        output_dir = os.path.join(base_path, config["csv"]["output_directory"])

        csv_path_list = glob(os.path.join(input_dir, "*.csv"))

        for path in csv_path_list:
            file_name = config["s3_info"]["file_name"] + os.path.basename(path)

            main(
                path,
                config["s3_info"]["bucket_name"],
                file_name,
                output_dir,
                config,
            )

    except Exception:
        msg = traceback.format_exc()
        print(msg)
        input("エラーが発生しました。Enterキーを押すと終了します。")
