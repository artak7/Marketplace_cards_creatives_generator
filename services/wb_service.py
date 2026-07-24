import json

from curl_cffi import requests
import random

class WildberriesService:
    """Выполняет официальные запросы к каталогу контента WB API с обходом антибота."""

    # ИСПРАВЛЕНО: Изменен домен на официальный эндпоинт для API контента
    BASE_URL = "https://content-api.wildberries.ru"

    @classmethod
    def _get_headers(cls, token: str) -> dict:
        """Формирует технические заголовки строго по спецификации WB API."""
        clean_token = str(token).strip()
        
        if clean_token.startswith("Bearer "):
            clean_token = clean_token.replace("Bearer ", "")

        return {
            "Authorization": clean_token, 
            "Content-Type": "application/json",
            # "Accept": "application/json", 
            # Добавляем стандартный User-Agent, чтобы curl_cffi не слал пустой
            # "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

    @classmethod
    def generate_ean13(cls) -> str:
        """Генерирует валидный штрихкод EAN-13 с контрольной цифрой (KISS/DRY)."""
        # Префикс 200 часто используется для внутренних штрихкодов на маркетплейсах
        base = "200" + "".join(str(random.randint(0, 9)) for _ in range(9))
        
        # Считаем контрольную сумму по официальной формуле стандарта EAN-13
        odds = sum(int(base[i]) for i in range(1, 12, 2))
        evens = sum(int(base[i]) for i in range(0, 12, 2))
        total = (odds * 3) + evens
        check_digit = (10 - (total % 10)) % 10
        return base + str(check_digit)
    
    @classmethod
    def is_valid_ean13(cls, barcode: str) -> bool:
        """Проверяет штрихкод на соответствие математическому стандарту EAN-13."""
        barcode = str(barcode).strip()
        if not barcode.isdigit() or len(barcode) != 13:
            return False
        
        base = barcode[:12]
        odds = sum(int(base[i]) for i in range(1, 12, 2))
        evens = sum(int(base[i]) for i in range(0, 12, 2))
        total = (odds * 3) + evens
        check_digit = (10 - (total % 10)) % 10
        return int(barcode[-1]) == check_digit
 	 

    @classmethod
    def create_card(
        cls, 
        token: str, 
        vendor_code: str, 
        title: str, 
        description: str,
        brand: str,
        size_val: str,
        density: str,
        composition: str,
        dimensions: dict,
        barcode: str  # КРИТИЧНО: Добавлен обязательный параметр баркода
    ) -> tuple[bool, str]:
        """Создает черновик карточки товара с исправленной структурой JSON под API v2."""
        url = f"{cls.BASE_URL}/content/v2/cards/upload"
        headers = cls._get_headers(token)

        # ИСПРАВЛЕНО: Приведено в строгое соответствие с требованиями JSON-схемы API v2 WB
        payload = [{
            "subjectID": 105,  # Предмет: Футболки
            "variants": [{
                "vendorCode": str(vendor_code),
                # "title": str(title)[:60],
                # "description": str(description)[:5000],
                "dimensions": {
                    "length": int(dimensions.get("length", 40)),
                    "width": int(dimensions.get("width", 30)),
                    "height": int(dimensions.get("height", 2))
                },
                # ИСПРАВЛЕНО: Теперь это строго массив объектов, а значения обернуты в списки []
                "characteristics": [
                    {"name": "Наименование", "value": [str(title)[:60]]},
                    {"name": "Описание", "value": [str(description)[:5000]]},
                    {"name": "Бренд", "value": [str(brand)]},
                    {"name": "Плотность", "value": [str(density)]},
                    {"name": "Состав", "value": [str(composition)]}
                ],
                # ИСПРАВЛЕНО: Внутрь каждого размера добавлен обязательный массив skus (баркод)
                "sizes": [{
                    "techSize": str(size_val),
                    "wbSize": str(size_val),
                    "skus": [str(barcode)]  # Без этого карточка уйдет в ошибку!
                }]
            }]
        }]

        # Для удобства отладки сохраняем слепок запроса в строку
        import json
        debug_payload_str = json.dumps(payload, ensure_ascii=False, indent=2)

        try:
            res = requests.post(
                url, 
                json=payload, 
                headers=headers,
                http_version="v1", 
                timeout=30
            )
            # Если статус 200, это только полдела. Возвращаем ответ для анализа в U

            if res.status_code == 200:
                return True, res.text
            else:
                # Если упало с ошибкой формата, возвращаем ответ сервера И отправленный JSON
                return False, f"Ответ WB: {res.text}\n\nОтправленный JSON для проверки:\n{debug_payload_str}"
        except Exception as e:
            return False, f"Ошибка сети curl_cffi: {str(e)}\n\nОтправленный JSON:\n{debug_payload_str}"

    @classmethod
    def get_cards_errors(cls, token: str) -> tuple[bool, dict | str]:
        """Возвращает список карточек, которые не прошли валидацию и упали в ошибки."""
        url = f"{cls.BASE_URL}/content/v2/cards/error/list"
        headers = cls._get_headers(token)
        
        # WB ожидает пустой JSON-объект в теле POST-запроса для вывода всех ошибок
        payload = {} 

        try:
            res = requests.post(
                url, 
                json=payload, 
                headers=headers,
                http_version="v1", 
                timeout=30
            )
            if res.status_code == 200:
                # Превращаем ответ в словарь, чтобы удобно прочитать его в Streamlit
                return True, res.json()
            else:
                return False, f"Ошибка API WB {res.status_code}: {res.text}"
        except Exception as e:
            return False, f"Ошибка сети при получении ошибок: {str(e)}"


    @classmethod
    def check_nm_id_once(cls, token: str, vendor_code: str) -> tuple[str | None, str]:
        """Делает ровно ОДИН запрос к WB, проверяя наличие карточки в ЛК (в успешных или ошибках)."""
        headers = cls._get_headers(token)
        list_url = f"{cls.BASE_URL}/content/v2/get/cards/list"

        try:
            # 1. Сначала смотрим в успешных карточках
            list_payload = {"settings": {"cursor": {"limit": 100}, "filter": {"withError": False}}}
            res = requests.post(list_url, json=list_payload, headers=headers, http_version="v1", timeout=15)
            
            if res.status_code == 200:
                cards = res.json().get("data", {}).get("cards", [])
                for card in cards:
                    if card.get("vendorCode") == vendor_code:
                        return str(card.get("nmID")), "SUCCESS"

            # 2. Если в успешных нет, проверяем список ошибок
            error_payload = {"settings": {"cursor": {"limit": 100}, "filter": {"withError": True}}}
            error_res = requests.post(list_url, json=error_payload, headers=headers, http_version="v1", timeout=15)
            
            if error_res.status_code == 200:
                error_cards = error_res.json().get("data", {}).get("cards", [])
                for card in error_cards:
                    if card.get("vendorCode") == vendor_code:
                        errors = card.get("errors", [])
                        error_text = errors[0] if errors else "Неизвестная ошибка валидации WB" # del [0] ?
                        return "ERROR_CARD", error_text

        except Exception as e:
            return None, f"Ошибка сети: {str(e)}"
            
        return None, "PROCESSING" # Карточка еще создается


    @classmethod
    def upload_media_v3_direct(cls, token: str, nm_id: str, image_url: str) -> bool:
        """Прямая отправка фото на актуальный эндпоинт v3 контента без задержек."""
        media_url = f"{cls.BASE_URL}/content/v3/media/file"
        headers = cls._get_headers(token)
        headers["X-Nm-Id"] = str(nm_id)
        
        payload = {"urls": [str(image_url)]}
        
        try:
            res = requests.post(media_url, json=payload, headers=headers, http_version="v1", timeout=20)
            return res.status_code == 200
        except Exception:
            return False

# ===============================OLD=====================================

    # @classmethod
    # def link_media(cls, token: str, vendor_code: str, image_url: str) -> bool:
    #     """
    #     Опрашивает WB, ищет nmId (включая черновики с ошибками) и привязывает фото.
    #     ИСПРАВЛЕНО: Заголовки и payload приведены к стандарту API v3 Media.
    #     """
    #     headers = cls._get_headers(token)
    #     nm_id = None
    #     list_url = f"{cls.BASE_URL}/content/v2/get/cards/list"

    #     print(f"[Медиа] Ожидаем появление карточки {vendor_code} в системе WB...")

    #     # Опрос в цикле (для Streamlit лучше уменьшить до 4 попыток по 10 сек или использовать spinner)
    #     for attempt in range(1, 7):
    #         time.sleep(15) 
    #         print(f"Попытка {attempt}/6 проверки статуса карточки...")
            
    #         try:
    #             # Шаг 1: Ищем среди успешно созданных карточек
    #             list_payload = {
    #                 "settings": {
    #                     "cursor": {"limit": 100},
    #                     "filter": {"withError": False}
    #                 }
    #             }
    #             res = requests.post(list_url, json=list_payload, headers=headers, http_version="v1", timeout=30)
                
    #             if res.status_code == 200:
    #                 cards = res.json().get("data", {}).get("cards", [])
    #                 for card in cards:
    #                     if card.get("vendorCode") == vendor_code:
    #                         nm_id = card.get("nmID")
    #                         print(f"[Успех] Карточка создана успешно! nmID: {nm_id}")
    #                         break
                
    #             if nm_id:
    #                 break

    #             # Шаг 2: Проверяем список карточек с ошибками
    #             error_payload = {
    #                 "settings": {
    #                     "cursor": {"limit": 100},
    #                     "filter": {"withError": True}
    #                 }
    #             }
    #             error_res = requests.post(list_url, json=error_payload, headers=headers, http_version="v1", timeout=30)
                
    #             if error_res.status_code == 200:
    #                 error_cards = error_res.json().get("data", {}).get("cards", [])
    #                 for card in error_cards:
    #                     if card.get("vendorCode") == vendor_code:
    #                         errors = card.get("errors", [])
    #                         error_text = errors[0] if errors else "Неизвестная ошибка валидации"
    #                         print(f"[Ошибка WB] Карточка {vendor_code} отклонена маркетплейсом!")
    #                         print(f"Причина отклонения: {error_text}")
    #                         return False

    #         except Exception as e:
    #             print(f"Ошибка при запросе к API во время ожидания: {e}")
    #             continue

    #     if not nm_id:
    #         print("[Таймаут] Карточка не появилась за 1.5 минуты.")
    #         return False

    #     # Шаг 3: Привязка медиа по правилам API v3
    #     print(f"[Медиа] Отправляем запрос на привязку фото к nmID {nm_id}...")
        
    #     # ИСПРАВЛЕНО: Изменен эндпоинт на актуальный v3/media/file
    #     media_url = f"{cls.BASE_URL}/content/v3/media/file"
        
    #     # ИСПРАВЛЕНО: Для загрузки медиа v3 идентификатор nmId передается в заголовке X-Nm-Id как строка
    #     media_headers = headers.copy()
    #     media_headers["X-Nm-Id"] = str(nm_id)

    #     # ИСПРАВЛЕНО: Тело запроса содержит ключ "urls", а не "data"
    #     media_payload = {
    #         "urls": [str(image_url)]
    #     }

    #     try:
    #         media_res = requests.post(
    #             media_url, 
    #             json=media_payload, 
    #             headers=media_headers, # Передаем обновленные заголовки с X-Nm-Id
    #             http_version="v1", 
    #             timeout=30
    #         )
    #         if media_res.status_code == 200:
    #             print("[Медиа] Фотография успешно отправлена на привязку к карточке!")
    #             return True
    #         else:
    #             print(f"[Медиа] WB отклонил привязку фото. Статус: {media_res.status_code}, Ответ: {media_res.text}")
    #             return False
    #     except Exception as e:
    #         print(f"[Медиа] Исключение при отправке фото: {e}")
    #         return False
