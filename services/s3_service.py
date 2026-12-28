import boto3
from io import BytesIO
from PIL import Image
from botocore.config import Config
from botocore.exceptions import ClientError
from i18n.translator import Translator

class S3Service:
    """Управляет загрузкой файлов в S3-совместимое хранилище и генерацией Presigned URLs."""

    def __init__(self, key_id: str, secret_key: str, endpoint: str, bucket_name: str, region: str = "us-east-1"):
        self.bucket = bucket_name
        self.endpoint = endpoint
        self.region = region or "us-east-1"

        s3_config = Config(
            signature_version="s3v4",
            s3={"addressing_style": "virtual"}
        ) if endpoint else None

        self.client = boto3.client(
            "s3",
            aws_access_key_id=key_id,
            aws_secret_access_key=secret_key,
            endpoint_url=endpoint,
            region_name=self.region,
            config=s3_config
        ) if all([key_id, secret_key, endpoint, bucket_name]) else None

    def upload_image(self, img: Image.Image, filename: str) -> str:
        if not self.client:
            raise ValueError(Translator.t("err_s3_not_configured"))

        # Безопасная конвертация RGBA -> RGB на белом фоне (исключает черный фон при прозрачности)
        rgba_img = img.convert("RGBA")
        white_bg = Image.new("RGB", rgba_img.size, (255, 255, 255))
        white_bg.paste(rgba_img, mask=rgba_img.split()[3])

        img_buffer = BytesIO()
        try:
            white_bg.save(img_buffer, format="JPEG", quality=95)
            img_buffer.seek(0)

            self.client.upload_fileobj(
                img_buffer,
                self.bucket,
                filename,
                ExtraArgs={"ContentType": "image/jpeg"}
            )

            return self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": filename},
                ExpiresIn=604800
            )
        except ClientError as e:
            raise RuntimeError(Translator.t("err_s3_upload", msg=e.response["Error"]["Message"]))
        finally:
            img_buffer.close()
            rgba_img.close()
            white_bg.close()
