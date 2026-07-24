from curl_cffi import requests
import time

class WildberriesService:
    """Выполняет официальные запросы к каталогу контента WB API с обходом антибота."""

    # ИСПРАВЛЕНО: Изменен домен на официальный эндпоинт для API контента
    BASE_URL = "https://content-api.wildberries.ru"

    @classmethod
    def _get_headers(cls, token: str) -> dict:
        """Формирует технические заголовки без лишней браузерной маскировки."""
        clean_token = str(token).strip()
        
        # ИСПРАВЛЕНО: Удален префикс "Bearer ", WB API принимает токен в чистом виде
        if clean_token.startswith("Bearer "):
            clean_token = clean_token.replace("Bearer ", "")

        return {
            "Authorization": clean_token, 
            "Content-Type": "application/json",
            "Accept": "application/json",
            # Добавляем стандартный User-Agent, чтобы curl_cffi не слал пустой
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

    @classmethod
    def create_card(
        cls, 
        token: str, 
        vendor_code: str, 
        title: str, 
        description: str,
        brand: str,          # Новый параметр
        size_val: str,       # Новый параметр
        density: str,        # Новый параметр
        composition: str,    # Новый параметр
        dimensions: dict     # Новый параметр
    ) -> tuple[bool, str]:
        """Создает черновик карточки товара с динамическими характеристиками из интерфейса."""
        url = f"{cls.BASE_URL}/content/v2/cards/upload"
        headers = cls._get_headers(token)

        # Подставляем переменные из интерфейса в JSON-структуру Wildberries
        payload = [{
            "subjectID": 105,  # Предмет: Футболки
            "variants": [{
                "vendorCode": str(vendor_code),
                "title": str(title)[:60],
                "description": str(description)[:5000],
                "brand": str(brand),
                "dimensions": {
                    "length": int(dimensions.get("length", 40)),
                    "width": int(dimensions.get("width", 30)),
                    "height": int(dimensions.get("height", 2))
                },
                "characteristics": [
                    {"name": "Плотность", "value": [str(density)]},
                    {"name": "Состав", "value": [str(composition)]}
                ],
                "sizes": [{
                    "techSize": str(size_val),
                    "wbSize": str(size_val)
                }]
            }]
        }]

        try:
            # Отправляем запрос через curl_cffi с откатом на HTTP/1.1
            res = requests.post(
                url, 
                json=payload, 
                headers=headers,
                http_version="v1", 
                timeout=30
            )
            is_success = res.status_code == 200
            return is_success, res.text
        except Exception as e:
            return False, f"Ошибка сети curl_cffi: {str(e)}"

    @classmethod
    def link_media(cls, token: str, vendor_code: str, image_url: str) -> bool:
        """
        Опрашивает WB, ищет nmId (включая черновики с ошибками) и привязывает фото.
        """
        headers = cls._get_headers(token)
        nm_id = None
        list_url = f"{cls.BASE_URL}/content/v2/get/cards/list"

        print(f"[Медиа] Ожидаем появление карточки {vendor_code} в системе WB...")

        # 6 попыток с шагом 15 секунд (всего 1.5 минуты)
        for attempt in range(1, 7):
            time.sleep(15)
            print(f"Попытка {attempt}/6 проверки статуса карточки...")
            
            try:
                # Шаг 1: Сначала ищем среди успешно созданных карточек
                list_payload = {
                    "settings": {
                        "cursor": {"limit": 100},
                        "filter": {"withError": False}  # Ищем успешные
                    }
                }
                res = requests.post(list_url, json=list_payload, headers=headers, http_version="v1", timeout=30)
                
                if res.status_code == 200:
                    cards = res.json().get("data", {}).get("cards", [])
                    for card in cards:
                        if card.get("vendorCode") == vendor_code:
                            nm_id = card.get("nmID")
                            print(f"[Успех] Карточка создана успешно! nmID: {nm_id}")
                            break
                
                if nm_id:
                    break  # Нашли nmID, выходим из цикла опроса

                # Шаг 2: Если в успешных нет, проверяем список карточек с ошибками
                error_payload = {
                    "settings": {
                        "cursor": {"limit": 100},
                        "filter": {"withError": True}  # Ищем карточки с ошибками валидации WB
                    }
                }
                error_res = requests.post(list_url, json=error_payload, headers=headers, http_version="v1", timeout=30)
                
                if error_res.status_code == 200:
                    error_cards = error_res.json().get("data", {}).get("cards", [])
                    for card in error_cards:
                        if card.get("vendorCode") == vendor_code:
                            errors = card.get("errors", [])
                            error_text = errors[0] if errors else "Неизвестная ошибка валидации"
                            print(f"[Ошибка WB] Карточка {vendor_code} отклонена маркетплейсом!")
                            print(f"Причина отклонения: {error_text}")
                            return False  # Дальше ждать нет смысла, карточку нужно пересоздавать

            except Exception as e:
                print(f"Ошибка при запросе к API во время ожидания: {e}")
                continue

        if not nm_id:
            print("[Таймаут] Карточка не появилась ни в успешных, ни в ошибочных за 1.5 минуты. Проверьте кабинет позже вручную.")
            return False

        # Шаг 3: Привязка медиа (выполняется только если нашли nm_id)
        print(f"[Медиа] Отправляем запрос на привязку фото к nmID {nm_id}...")
        media_url = f"{cls.BASE_URL}/content/v3/media/save"
        media_payload = {"nmId": int(nm_id), "data": [str(image_url)]}

        try:
            media_res = requests.post(media_url, json=media_payload, headers=headers, http_version="v1", timeout=30)
            if media_res.status_code == 200:
                print("[Медиа] Фотография успешно привязана к карточке!")
                return True
            else:
                print(f"[Медиа] WB принял nmID, но отказался привязать фото. Ответ: {media_res.text}")
                return False
        except Exception as e:
            print(f"[Медиа] Исключение при отправке фото: {e}")
            return False
