import streamlit as st
from config import Config

class Translator:
    """Сервис локализации интерфейса, промптов и исключений (SRP & Open/Closed)."""

    TRANSLATIONS = {
        "ru": {
            "page_title": "Генератор карточек одежды",
            "app_title": "🎨 Генератор карточек одежды для WB",
            "lang_label": "🌐 Язык / Language",
            # Sidebar
            "sb_header": "⚙️ Настройки нейросетей",
            "sb_llm_sub": "🧠 Генерация идей и SEO",
            "sb_llm_prov": "Провайдер текста:",
            "sb_llm_url": "Base URL (с /v1 на конце):",
            "sb_llm_custom_model": "ID модели:",
            "sb_llm_custom_key": "API-ключ:",
            "sb_llm_model": "Модель текста:",
            "sb_llm_key_fmt": "API-ключ ({env}):",
            "sb_img_sub": "🎨 Генерация принтов",
            "sb_img_prov": "Провайдер картинок:",
            "sb_img_model": "Модель графики:",
            # SEO Step
            "seo_shape": "📐 Форма принта:",
            "seo_shape_help": "Влияет на композицию промпта и форму вырезки при наложении на футболку",
            "seo_btn": "🤖 Придумать идею и SEO-текст ({prov})",
            "seo_spinner": "Генерируем свежую идею через {prov}...",
            "seo_success": "Идея и SEO-тексты успешно созданы!",
            "seo_sub": "📝 Настройка контента карточки",
            "seo_title": "Название товара для WB:",
            "seo_desc": "SEO-описание товара:",
            "seo_prompt": "Промпт для генерации принта:",
            # Infographic Step
            "inf_expander": "🎨 Настройка мокапа, инфографики и параметров WB",
            "inf_mockup_sub": "##### 👕 Выбор базового мокапа товара",
            "inf_tpl_label": "Готовый шаблон из библиотеки:",
            "inf_tpl_help": "Используется, если не загружен свой файл справа",
            "inf_upload_label": "Или загрузите свой мокап (PNG/JPG):",
            "inf_upload_help": "Переопределяет выбранный слева стандартный шаблон",
            "inf_badges_sub": "##### 🏷 Визуальные плашки на фото",
            "inf_b1_en": "Включить первую плашку",
            "inf_b1_txt": "Текст первой:",
            "inf_b1_col": "Цвет первой:",
            "inf_b2_en": "Включить вторую плашку",
            "inf_b2_txt": "Текст второй:",
            "inf_b2_col": "Цвет второй:",
            "inf_wb_sub": "##### 🛠 Характеристики для карточки Wildberries",
            "inf_brand": "Бренд (Brand):",
            "inf_size": "Размер (Size):",
            "inf_density": "Плотность ткани:",
            "inf_comp": "Состав:",
            "inf_dim_sub": "##### 📦 Габариты и вес упаковки",
            "inf_len": "Длина (см):",
            "inf_wid": "Ширина (см):",
            "inf_hei": "Высота (см):",
            "inf_weight": "Вес упаковки (г):",
            "inf_cert_sub": "##### 📄 Сертификация и маркировка",
            "inf_tnved": "Код ТН ВЭД:",
            "inf_tnved_help": "6109100000 — для хлопковых футболок. Обязательно для Честного Знака!",
            # Render Step
            "ren_btn_gen": "🚀 Создать принт и карточку ({prov})",
            "ren_btn_reapply": "🏷 Обновить только инфографику / мокап",
            "ren_reapply_help": "Мгновенно перерисует форму принта, плашки и шаблон футболки без вызова ИИ",
            "ren_warn_empty": "Промпт не должен быть пустым.",
            "ren_spinner": "Рисуем принт через {prov}...",
            "ren_err_gen": "Ошибка при генерации: {err}",
            "ren_err_reapply": "Ошибка при обновлении инфографики: {err}",
            "ren_cap_print": "Сгенерированный принт (исходник)",
            "ren_cap_final": "Финальная карточка",
            # Export Step
            "exp_sub": "📦 Экспорт карточки на Wildberries (Официальный API v2/v3)",
            "exp_s3_err": "⚠️ S3 Сервис не настроен. Проверьте переменные S3_* в .env файле.",
            "exp_wb_token": "Введите ваш токен WB API (с правами Контент):",
            "exp_vendor": "Артикул товара (Vendor Code):",
            "exp_barcode": "Штрихкод товара (EAN-13):",
            "exp_barcode_help": "Вы можете ввести свой штрихкод или оставить автоматически сгенерированный системой.",
            "exp_def_title": "Футболка с принтом",
            "exp_def_desc": "Стильная футболка",
            "exp_step1_btn": "📤 Шаг 1: Создать карточку на WB",
            "exp_warn_token": "Пожалуйста, укажите токен WB API.",
            "exp_err_ean": "❌ Некорректный штрихкод! Он должен состоять строго из 13 цифр и соответствовать контрольной сумме EAN-13.",
            "exp_spinner_s1": "Загрузка в облако и отправка на WB...",
            "exp_log_s1_hdr": "=== ЭТАП 1: Загрузка изображения в S3 ===",
            "exp_log_s1_send": "Отправка файла '{filename}' в бакет S3...",
            "exp_log_s1_ok": "✅ Изображение успешно сохранено в облаке (Presigned URL сформирован)!",
            "exp_log_s2_hdr": "\n=== ЭТАП 2: Отправка JSON-карточки в Wildberries ===",
            "exp_log_s2_meta": "Артикул: {vendor} | Штрихкод: {barcode}",
            "exp_log_s2_resp": "Ответ от API WB:\n{resp}",
            "exp_s1_ok": "✅ Запрос на создание принят Wildberries! Переходите к Шагу 2.",
            "exp_s1_err": "Ошибка при создании карточки. Изучите ответ WB в логе выше.",
            "exp_log_exc": "\n❌ ИСКЛЮЧЕНИЕ: {err}",
            "exp_err_export": "Ошибка экспорта: {err}",
            "exp_s2_sub": "🖼️ Шаг 2: Статус карточки и привязка медиа",
            "exp_s2_info": "Выгруженный артикул: `{vendor}`. Роботы WB обрабатывают его.",
            "exp_s2_check_btn": "🔄 Проверить статус и привязать фото",
            "exp_s2_spinner": "Проверяем базу ЛК Wildberries...",
            "exp_s2_rejected": "❌ Карточка отклонена маркетплейсом из-за ошибок в данных!",
            "exp_s2_reason": "Причина от WB: {msg}",
            "exp_s2_created": "🎉 Карточка создана! Номенклатура (nmID): {nm_id}",
            "exp_s2_media_ok": "🌟 Карточка и фотография успешно загружены в личный кабинет WB!",
            "exp_s2_media_err": "Карточка создана, но WB отклонил привязку фото: {msg}",
            "exp_s2_wait": "⏳ Карточка еще в очереди на серверах WB. Подождите 15–30 секунд и нажмите снова.",
            "exp_s2_errlog_btn": "🔍 Журнал ошибок API WB",
            "exp_s2_reset_btn": "❌ Сбросить",
            "exp_s2_reset_help": "Отменить текущую сессию выгрузки",
            "exp_errlog_spinner": "Запрашиваем журнал ошибок...",
            "exp_errlog_conn": "Ошибка соединения: {res}",
            "exp_errlog_item": "Артикул **{vendor}** -> {err}",
            "exp_errlog_ok": "🎉 Ошибок валидации в личном кабинете WB не обнаружено.",
            "exp_dl_btn": "📥 Скачать готовую карточку на ПК",
            # Exceptions (Services)
            "err_llm_no_key": "Не указан API-ключ для {prov}.",
            "err_llm_no_url_model": "Укажите Base URL и название модели в сайдбаре.",
            "err_llm_json": "Нейросеть вернула ответ не в формате JSON. Нажмите кнопку еще раз или выберите другую модель.",
            "err_llm_api": "Ошибка API ({prov}): {err}",
            "err_img_unknown_prov": "Неизвестный провайдер изображений: {prov}",
            "err_img_poll_not_img": "Pollinations.ai вернул ошибку вместо изображения. Попробуйте Hugging Face или Cloudflare.",
            "err_img_hf_no_key": "Для Hugging Face укажите HF_TOKEN в сайдбаре или .env.",
            "err_img_hf_api": "Ошибка Hugging Face: {err}",
            "err_img_cf_no_key": "Для Cloudflare Workers AI укажите Account ID и API Token в сайдбаре или .env.",
            "err_img_cf_api": "Ошибка Cloudflare AI ({code}): {text}",
            "err_img_cf_no_img": "Cloudflare AI не вернул изображение в ответе.",
            "err_img_fal_no_key": "Для Fal.ai (Ideogram / Recraft) укажите FAL_KEY в сайдбаре или .env.",
            "err_img_fal_api": "Ошибка Fal.ai ({code}): {text}",
            "err_img_fal_empty": "Fal.ai вернул пустой список изображений.",
            "err_mockup_open": "Не удалось открыть шаблон мокапа: {err}",
            # Defaults
            "def_b1": "100% ХЛОПОК",
            "def_b2": "OVERSIZE КРОЙ",
            "def_brand": "Нет бренда",
            "def_density": "180 г/кв.м",
            "def_comp": "Хлопок 100%",
            # WB Service Errors
            "err_wb_create": "Ошибка WB ({code}): {text}",
            "err_wb_net": "Сетевая ошибка: {err}",
            "err_wb_api": "Ошибка API WB {code}: {text}",
            "err_wb_net_short": "Ошибка сети: {err}",
            "err_wb_unknown_val": "Неизвестная ошибка валидации WB",
            "err_wb_media": "WB отклонил медиа ({code}): {text}",
            # S3 Service Errors
            "err_s3_not_configured": "S3 сервис не настроен. Проверьте ключи и имя бакета в .env.",
            "err_s3_upload": "Ошибка облачного хранилища S3: {msg}",
        },
        "en": {
            "page_title": "Apparel Product Card Generator",
            "app_title": "🎨 Apparel Mockup & Card Generator",
            "lang_label": "🌐 Язык / Language",
            # Sidebar
            "sb_header": "⚙️ AI Providers Settings",
            "sb_llm_sub": "🧠 Idea & SEO Generation",
            "sb_llm_prov": "Text Provider:",
            "sb_llm_url": "Base URL (ending with /v1):",
            "sb_llm_custom_model": "Model ID:",
            "sb_llm_custom_key": "API Key:",
            "sb_llm_model": "Text Model:",
            "sb_llm_key_fmt": "API Key ({env}):",
            "sb_img_sub": "🎨 Print Image Generation",
            "sb_img_prov": "Image Provider:",
            "sb_img_model": "Image Model:",
            # SEO Step
            "seo_shape": "📐 Print Shape:",
            "seo_shape_help": "Controls prompt composition and crop mask when applied to the t-shirt",
            "seo_btn": "🤖 Generate Idea & SEO Copy ({prov})",
            "seo_spinner": "Generating fresh concept via {prov}...",
            "seo_success": "Concept and SEO copy generated!",
            "seo_sub": "📝 Product Listing Content",
            "seo_title": "Product Title:",
            "seo_desc": "SEO Product Description:",
            "seo_prompt": "Print Generation Prompt:",
            # Infographic Step
            "inf_expander": "🎨 Mockup, Badges & Product Specs",
            "inf_mockup_sub": "##### 👕 Base Apparel Mockup",
            "inf_tpl_label": "Built-in template:",
            "inf_tpl_help": "Used if no custom file is uploaded on the right",
            "inf_upload_label": "Or upload custom mockup (PNG/JPG):",
            "inf_upload_help": "Overrides the standard template on the left",
            "inf_badges_sub": "##### 🏷 Infographic Badges on Photo",
            "inf_b1_en": "Enable first badge",
            "inf_b1_txt": "First badge text:",
            "inf_b1_col": "First badge color:",
            "inf_b2_en": "Enable second badge",
            "inf_b2_txt": "Second badge text:",
            "inf_b2_col": "Second badge color:",
            "inf_wb_sub": "##### 🛠 Marketplace Product Specifications",
            "inf_brand": "Brand:",
            "inf_size": "Size:",
            "inf_density": "Fabric Density:",
            "inf_comp": "Composition:",
            "inf_dim_sub": "##### 📦 Package Dimensions & Weight",
            "inf_len": "Length (cm):",
            "inf_wid": "Width (cm):",
            "inf_hei": "Height (cm):",
            "inf_weight": "Package Weight (g):",
            "inf_cert_sub": "##### 📄 Certification & Customs Code",
            "inf_tnved": "HS / TNVED Code:",
            "inf_tnved_help": "6109100000 — cotton t-shirts.",
            # Render Step
            "ren_btn_gen": "🚀 Generate Print & Card ({prov})",
            "ren_btn_reapply": "🏷 Refresh Mockup & Badges Only",
            "ren_reapply_help": "Instantly re-applies print shape, badges, and mockup without calling AI",
            "ren_warn_empty": "Prompt cannot be empty.",
            "ren_spinner": "Rendering print via {prov}...",
            "ren_err_gen": "Generation error: {err}",
            "ren_err_reapply": "Mockup update error: {err}",
            "ren_cap_print": "Generated Print (Raw)",
            "ren_cap_final": "Final Product Card",
            # Export Step
            "exp_sub": "📦 Export Product Card to Wildberries (Official API v2/v3)",
            "exp_s3_err": "⚠️ S3 Service is not configured. Check S3_* variables in your .env file.",
            "exp_wb_token": "Enter your WB API Token (Content permissions):",
            "exp_vendor": "Vendor Code (SKU):",
            "exp_barcode": "Product Barcode (EAN-13):",
            "exp_barcode_help": "Enter your own barcode or keep the auto-generated EAN-13.",
            "exp_def_title": "Graphic Print T-Shirt",
            "exp_def_desc": "Stylish graphic t-shirt",
            "exp_step1_btn": "📤 Step 1: Create Card on WB",
            "exp_warn_token": "Please provide your WB API token.",
            "exp_err_ean": "❌ Invalid barcode! It must be exactly 13 digits with a valid EAN-13 checksum.",
            "exp_spinner_s1": "Uploading to cloud storage and sending to WB...",
            "exp_log_s1_hdr": "=== STAGE 1: Uploading Image to S3 ===",
            "exp_log_s1_send": "Uploading '{filename}' to S3 bucket...",
            "exp_log_s1_ok": "✅ Image saved to cloud storage (Presigned URL generated)!",
            "exp_log_s2_hdr": "\n=== STAGE 2: Sending JSON Card to Wildberries ===",
            "exp_log_s2_meta": "Vendor Code: {vendor} | Barcode: {barcode}",
            "exp_log_s2_resp": "WB API Response:\n{resp}",
            "exp_s1_ok": "✅ Creation request accepted by Wildberries! Proceed to Step 2.",
            "exp_s1_err": "Failed to create card. Check WB API response in the log above.",
            "exp_log_exc": "\n❌ EXCEPTION: {err}",
            "exp_err_export": "Export error: {err}",
            "exp_s2_sub": "🖼️ Step 2: Card Status & Media Attachment",
            "exp_s2_info": "Uploaded Vendor Code: {vendor}. WB servers are processing it.",
            "exp_s2_check_btn": "🔄 Check Status & Attach Photo",
            "exp_s2_spinner": "Checking Wildberries seller database...",
            "exp_s2_rejected": "❌ Card rejected by marketplace due to validation errors!",
            "exp_s2_reason": "WB Reason: {msg}",
            "exp_s2_created": "🎉 Card created! Nomenclature (nmID): {nm_id}",
            "exp_s2_media_ok": "🌟 Card and product image successfully uploaded to WB!",
            "exp_s2_media_err": "Card created, but WB rejected photo upload: {msg}",
            "exp_s2_wait": "⏳ Card is still queued on WB servers. Wait 15–30 seconds and try again.",
            "exp_s2_errlog_btn": "🔍 WB API Error Log",
            "exp_s2_reset_btn": "❌ Reset",
            "exp_s2_reset_help": "Cancel current upload session",
            "exp_errlog_spinner": "Fetching error log...",
            "exp_errlog_conn": "Connection error: {res}",
            "exp_errlog_item": "Vendor Code {vendor} -> {err}",
            "exp_errlog_ok": "🎉 No validation errors found in WB seller dashboard.",
            "exp_dl_btn": "📥 Download Final Card (JPG)",
            # Exceptions (Services)
            "err_llm_no_key": "API key is missing for {prov}.",
            "err_llm_no_url_model": "Please specify Base URL and model name in the sidebar.",
            "err_llm_json": "The AI model returned a non-JSON response. Click the button again or choose another model.",
            "err_llm_api": "API Error ({prov}): {err}",
            "err_img_unknown_prov": "Unknown image provider: {prov}",
            "err_img_poll_not_img": "Pollinations.ai returned an error instead of an image. Try Hugging Face or Cloudflare.",
            "err_img_hf_no_key": "For Hugging Face, please provide HF_TOKEN in the sidebar or .env.",
            "err_img_hf_api": "Hugging Face error: {err}",
            "err_img_cf_no_key": "For Cloudflare Workers AI, please provide Account ID and API Token in the sidebar or .env.",
            "err_img_cf_api": "Cloudflare AI error ({code}): {text}",
            "err_img_cf_no_img": "Cloudflare AI did not return an image in the response.",
            "err_img_fal_no_key": "For Fal.ai (Ideogram / Recraft), please provide FAL_KEY in the sidebar or .env.",
            "err_img_fal_api": "Fal.ai error ({code}): {text}",
            "err_img_fal_empty": "Fal.ai returned an empty image list.",
            "err_mockup_open": "Failed to open mockup template: {err}",
            # Defaults
            "def_b1": "100% COTTON",
            "def_b2": "OVERSIZE FIT",
            "def_brand": "No Brand",
            "def_density": "180 gsm",
            "def_comp": "100% Cotton",
            # WB Service Errors
            "err_wb_create": "WB Error ({code}): {text}",
            "err_wb_net": "Network error: {err}",
            "err_wb_api": "WB API Error {code}: {text}",
            "err_wb_net_short": "Network error: {err}",
            "err_wb_unknown_val": "Unknown WB validation error",
            "err_wb_media": "WB rejected media ({code}): {text}",
            # S3 Service Errors
            "err_s3_not_configured": "S3 service is not configured. Check your keys and bucket name in .env.",
            "err_s3_upload": "S3 cloud storage error: {msg}",
        }
    }
    
    SHAPES = {
        "ru": {
            "✨ Без фигуры (свободный силуэт / вырезка)": "free",
            "🏛 Арка (винтажный постер / города / природа)": "arch",
            "⭕ Круг / Эмблема": "circle",
            "🛡 Щит / Спортивный герб": "shield",
            "🖼 Вертикальный постер (3:4)": "poster",
            "⬜ Квадрат со скруглёнными углами": "square",
        },
        "en": {
            "✨ No Frame (Free Die-Cut Silhouette)": "free",
            "🏛 Arch (Vintage Poster / Cities / Nature)": "arch",
            "⭕ Circle / Emblem Badge": "circle",
            "🛡 Shield / Sports Crest": "shield",
            "🖼 Vertical Editorial Poster (3:4)": "poster",
            "⬜ Rounded Square": "square",
        }
    }
    
    TEMPLATES = {
        "ru": {
            "Серая оверсайз (Стандарт)": "tshirt_base_grey.png",
            "Базовая модель №1": "tshirt_base.png",
            "Базовая модель №2": "tshirt_base_2.png",
        },
        "en": {
            "Grey Oversize (Standard)": "tshirt_base_grey.png",
            "Basic Model #1": "tshirt_base.png",
            "Basic Model #2": "tshirt_base_2.png",
        }
    }

    COLORS = {
        "ru": {
            "Фиолетовый (#7914e6)": "#7914e6",
            "Бирюзовый (#14bde6)": "#14bde6",
            "Черный (#111111)": "#111111",
            "Графитовый (#2c3e50)": "#2c3e50",
            "Красный (#e74c3c)": "#e74c3c",
            "Зеленый (#2ecc71)": "#2ecc71",
            "Оранжевый (#e67e22)": "#e67e22",
        },
        "en": {
            "Purple (#7914e6)": "#7914e6",
            "Cyan (#14bde6)": "#14bde6",
            "Black (#111111)": "#111111",
            "Graphite (#2c3e50)": "#2c3e50",
            "Red (#e74c3c)": "#e74c3c",
            "Green (#2ecc71)": "#2ecc71",
            "Orange (#e67e22)": "#e67e22",
        }
    }

    @classmethod
    def get_lang(cls) -> str:
        return st.session_state.get("ui_lang", "ru")

    @classmethod
    def t(cls, key: str, lang: str | None = None, **kwargs) -> str:
        active_lang = lang or cls.get_lang()
        text = cls.TRANSLATIONS.get(active_lang, cls.TRANSLATIONS["ru"]).get(key, key)
        return text.format(**kwargs) if kwargs else text

    @classmethod
    def llm_provider_label(cls, provider_id: str, lang: str | None = None) -> str:
        active_lang = lang or cls.get_lang()
        labels = Config.LLM_PROVIDERS[provider_id]["label"]
        return labels.get(active_lang, labels["ru"])

    @classmethod
    def img_provider_label(cls, provider_id: str, lang: str | None = None) -> str:
        active_lang = lang or cls.get_lang()
        labels = Config.IMAGE_PROVIDERS[provider_id]["label"]
        return labels.get(active_lang, labels["ru"])

    @classmethod
    def shapes(cls) -> dict[str, str]:
        return cls.SHAPES[cls.get_lang()]

    @classmethod
    def templates(cls) -> dict[str, str]:
        return cls.TEMPLATES[cls.get_lang()]

    @classmethod
    def colors(cls) -> dict[str, str]:
        return cls.COLORS[cls.get_lang()]