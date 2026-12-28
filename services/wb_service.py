import json
import random
from curl_cffi import requests
from i18n.translator import Translator

class WildberriesService:
    """Официальный клиент WB Content API v2/v3."""

    BASE_URL = "https://" + "content-api" + ".wildberries.ru"

    @classmethod
    def _get_headers(cls, token: str) -> dict:
        clean_token = str(token).strip().removeprefix("Bearer ").strip()
        return {
            "Authorization": clean_token,
            "Content-Type": "application/json"
        }

    @staticmethod
    def _calc_ean13_check_digit(base12: str) -> int:
        odds = sum(int(base12[i]) for i in range(1, 12, 2))
        evens = sum(int(base12[i]) for i in range(0, 12, 2))
        return (10 - ((odds * 3) + evens) % 10) % 10

    @classmethod
    def generate_ean13(cls) -> str:
        base = "200" + "".join(str(random.randint(0, 9)) for _ in range(9))
        return base + str(cls._calc_ean13_check_digit(base))

    @classmethod
    def is_valid_ean13(cls, barcode: str) -> bool:
        barcode = str(barcode).strip()
        if not barcode.isdigit() or len(barcode) != 13:
            return False
        return int(barcode[-1]) == cls._calc_ean13_check_digit(barcode[:12])

    @classmethod
    def create_card(
        cls, token: str, vendor_code: str, title: str, description: str,
        brand: str, size_val: str, density: str, composition: str,
        weight: str, dimensions: dict, barcode: str, tnved: str, subject_id: int = 212
    ) -> tuple[bool, str]:
        url = f"{cls.BASE_URL}/content/v2/cards/upload"
        headers = cls._get_headers(token)

        try:
            weight_in_kg = float(str(weight).strip()) / 1000.0
        except Exception:
            weight_in_kg = 0.3

        payload = [{
            "subjectID": subject_id,
            "variants": [{
                "vendorCode": str(vendor_code),
                "dimensions": {
                    "length": int(dimensions.get("length", 40)),
                    "width": int(dimensions.get("width", 30)),
                    "height": int(dimensions.get("height", 2)),
                    "weightBrutto": weight_in_kg
                },
                "characteristics": [
                    {"name": "Наименование", "value": [str(title)[:60]]},
                    {"name": "Описание", "value": [str(description)[:5000]]},
                    {"name": "Бренд", "value": [str(brand)]},
                    {"name": "Плотность", "value": [str(density)]},
                    {"name": "Состав", "value": [str(composition)]},
                    {"name": "ТН ВЭД", "value": [str(tnved).strip()]}
                ],
                "sizes": [{
                    "techSize": str(size_val),
                    "wbSize": str(size_val),
                    "skus": [str(barcode)]
                }]
            }]
        }]

        debug_payload = json.dumps(payload, ensure_ascii=False, indent=2)
        try:
            res = requests.post(url, json=payload, headers=headers, http_version="v1", timeout=30)
            if res.status_code == 200:
                return True, res.text
            err_msg = Translator.t("err_wb_create", code=res.status_code, text=res.text)
            return False, f"{err_msg}\n\nJSON:\n{debug_payload}"
        except Exception as e:
            err_msg = Translator.t("err_wb_net", err=str(e))
            return False, f"{err_msg}\n\nJSON:\n{debug_payload}"

    @classmethod
    def get_cards_errors(cls, token: str) -> tuple[bool, dict | str]:
        url = f"{cls.BASE_URL}/content/v2/cards/error/list"
        try:
            res = requests.post(url, json={}, headers=cls._get_headers(token), http_version="v1", timeout=30)
            if res.status_code == 200:
                return True, res.json()
            return False, Translator.t("err_wb_api", code=res.status_code, text=res.text)
        except Exception as e:
            return False, Translator.t("err_wb_net_short", err=str(e))

    @classmethod
    def check_nm_id_once(cls, token: str, vendor_code: str) -> tuple[str | None, str]:
        headers = cls._get_headers(token)
        list_url = f"{cls.BASE_URL}/content/v2/get/cards/list"

        try:
            # 1. Ищем точечно по артикулу среди принятых карточек
            payload_ok = {"settings": {"cursor": {"limit": 10}, "filter": {"textSearch": vendor_code, "withError": False}}}
            res = requests.post(list_url, json=payload_ok, headers=headers, http_version="v1", timeout=15)
            if res.status_code == 200:
                for card in res.json().get("data", {}).get("cards", []):
                    if card.get("vendorCode") == vendor_code:
                        return str(card.get("nmID")), "SUCCESS"

            # 2. Ищем среди карточек с ошибками
            payload_err = {"settings": {"cursor": {"limit": 10}, "filter": {"textSearch": vendor_code, "withError": True}}}
            err_res = requests.post(list_url, json=payload_err, headers=headers, http_version="v1", timeout=15)
            if err_res.status_code == 200:
                for card in err_res.json().get("data", {}).get("cards", []):
                    if card.get("vendorCode") == vendor_code:
                        errors = card.get("errors", [])
                        return "ERROR_CARD", "; ".join(errors) if errors else Translator.t("err_wb_unknown_val")
        except Exception as e:
            return None, Translator.t("err_wb_net_short", err=str(e))

        return None, "PROCESSING"

    @classmethod
    def upload_media_v3_direct(cls, token: str, nm_id: str, image_url: str) -> tuple[bool, str]:
        """Привязка фото по внешней ссылке через актуальный эндпоинт /content/v3/media/save."""
        media_url = f"{cls.BASE_URL}/content/v3/media/save"
        headers = cls._get_headers(token)
        headers["X-Nm-Id"] = str(nm_id)

        payload = {"data": [str(image_url)]}
        try:
            res = requests.post(media_url, json=payload, headers=headers, http_version="v1", timeout=25)
            if res.status_code == 200:
                return True, "OK"
            return False, Translator.t("err_wb_media", code=res.status_code, text=res.text)
        except Exception as e:
            return False, str(e)
