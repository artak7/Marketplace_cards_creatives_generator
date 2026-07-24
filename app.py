import streamlit as st
from io import BytesIO
from config import Config
from services.ai_service import AIService
from services.image_service import ImageService
from services.s3_service import S3Service
from services.wb_service import WildberriesService
import shortuuid

# Instantiate services
ai_service = AIService(Config.GROQ_API_KEY)
s3_service = S3Service(
    key_id=Config.S3_ACCESS_KEY_ID,
    secret_key=Config.S3_SECRET_ACCESS_KEY,
    endpoint=Config.S3_ENDPOINT_URL,
    bucket_name=Config.S3_BUCKET_NAME
)

# Page setups
st.set_page_config(page_title="Генератор карточек одежды", layout="wide")
st.title("🎨 Генератор карточек одежды для WB")
# st.caption("Рефакторинг на основе SOLID / DRY / KISS")

# State setups
for key, default in [
    ("clean_mockup", None), ("current_prompt", ""), ("wb_title", ""), 
    ("wb_description", ""), ("b1_text", "100% ХЛОПОК"), ("b2_text", "OVERSIZE КРОЙ")
]:
    if key not in st.session_state:
        st.session_state[key] = default

# 🤖 STEP 1: SEO Generator (Groq)
if st.button("🤖 Придумать идею и SEO-текст (Groq)"):
    if not Config.GROQ_API_KEY:
        st.error("Пожалуйста, настройте GROQ_API_KEY в .env файле.")
    else:
        with st.spinner("Генерируем креативы в Groq..."):
            try:
                data = ai_service.generate_seo_content()
                st.session_state.current_prompt = data.get("prompt", "")
                st.session_state.wb_title = data.get("title", "")
                st.session_state.wb_description = data.get("description", "")
                st.success("Идея и SEO-тексты успешно созданы!")
            except Exception as e:
                st.error(f"Ошибка Groq: {e}")

# 📝 STEP 2: Content Tuning
st.subheader("📝 Настройка контента карточки")
user_title = st.text_input("Название товара для WB:", value=st.session_state.wb_title)
user_description = st.text_area("SEO-описание товара:", value=st.session_state.wb_description, height=120)
user_prompt = st.text_area("Промпт для генерации принта (Pollinations):", value=st.session_state.current_prompt, height=80)

# 🎨 STEP 3: Badge Adjustments & WB Characteristics
with st.expander("🎨 Настройка инфографики и параметров WB"):
    color_options = list(Config.COLOR_MAP.keys())
    
    # --- Блок 1: Настройка визуальных плашек ---
    st.markdown("##### 🏷 Визуальные плашки на фото")
    col1, col2 = st.columns(2)
    with col1:
        b1_enabled = st.checkbox("Включить первую плашку", value=True)
        b1_text = st.text_input("Текст первой:", value=st.session_state.b1_text)
        b1_color = st.selectbox("Цвет первой:", color_options, index=0)
    with col2:
        b2_enabled = st.checkbox("Включить вторую плашку", value=True)
        b2_text = st.text_input("Текст второй:", value=st.session_state.b2_text)
        b2_color = st.selectbox("Цвет второй:", color_options, index=1)
        
    st.markdown("---")
    
    # --- Блок 2: Характеристики для карточки Wildberries ---
    st.markdown("##### 🛠 Характеристики для карточки Wildberries")
    col_brand, col_size = st.columns(2)
    with col_brand:
        # Сохраняем в session_state, чтобы Шаг 5 гарантированно увидел эти данные после перезапуска страницы
        st.session_state["wb_brand"] = st.text_input("Бренд (Brand):", value=st.session_state.get("wb_brand", "ИИ Тренды"))
    with col_size:
        st.session_state["wb_size"] = st.text_input("Размер (Size):", value=st.session_state.get("wb_size", "42"), help="Tech и WB размер совпадут")
        
    col_density, col_composition = st.columns(2)
    with col_density:
        st.session_state["wb_density"] = st.text_input("Плотность ткани:", value=st.session_state.get("wb_density", "180 г/кв.м"))
    with col_composition:
        st.session_state["wb_composition"] = st.text_input("Состав:", value=st.session_state.get("wb_composition", "Хлопок 100%"))
        
    st.markdown("##### 📦 Габариты упаковки (в см)")
    col_l, col_w, col_h = st.columns(3)
    with col_l:
        st.session_state["dim_length"] = st.number_input("Длина:", min_value=1, max_value=100, value=st.session_state.get("dim_length", 40))
    with col_w:
        st.session_state["dim_width"] = st.number_input("Ширина:", min_value=1, max_value=100, value=st.session_state.get("dim_width", 30))
    with col_h:
        st.session_state["dim_height"] = st.number_input("Высота:", min_value=1, max_value=100, value=st.session_state.get("dim_height", 2))

# 🚀 STEP 4: Render
if st.button("🚀 Создать принт и карточку"):
    if not user_prompt.strip():
        st.warning("Промпт не должен быть пустым.")
    else:
        with st.spinner("Создаём шедевр..."):
            try:
                # 1. Image generation
                print_img = ai_service.generate_print_image(user_prompt)
                # Сохраняем принт в сессию, чтобы он не стерся при клике на выгрузку ВБ
                st.session_state.print_img = print_img
                
                # 2. Mockup composition
                mockup = ImageService.create_mockup("tshirt_base_grey.png", print_img)
                st.session_state.clean_mockup = mockup
                
                # 3. Apply infographic labels
                badges = [
                    {"enabled": b1_enabled, "text": b1_text, "color": Config.COLOR_MAP[b1_color]},
                    {"enabled": b2_enabled, "text": b2_text, "color": Config.COLOR_MAP[b2_color]}
                ]
                final_card = ImageService.apply_infographics(mockup, badges)
                st.session_state.final_card = final_card
                
                # Принудительно перезапускаем скрипт, чтобы управление сразу перешло 
                # к стабильному блоку отрисовки и выгрузки ниже
                st.rerun()
                    
            except Exception as e:
                st.error(f"Ошибка при генерации: {e}")


# =====================================================================
# СТАБИЛЬНЫЙ БЛОК ОТРИСОВКИ И ВЫГРУЗКИ (Вынесен ЗА пределы кнопки Шага 4)
# Выполняется всегда, когда в памяти сессии существует готовая карточка
# =====================================================================
if "final_card" in st.session_state and st.session_state.final_card:
    
    # Render results in columns — теперь они зафиксированы и не пропадут
    c1, c2 = st.columns(2)
    with c1:
        if "print_img" in st.session_state:
            st.image(st.session_state.print_img, caption="Сгенерированный принт", use_container_width=True)
    with c2:
        st.image(st.session_state.final_card, caption="Финальная карточка", use_container_width=True)

    # 📤 STEP 5: Wildberries Uploads & Downloads
    st.markdown("---")
    st.subheader("📦 Автоматическая выгрузка на Wildberries")
    
    # Защита: проверяем, инициализирован ли s3_service
    # Если s3_service — это None или не настроен, кнопка должна быть заблокирована
    s3_ready = s3_service is not None
    
    # Фиксируем шаблон артикула в сессии, чтобы он не перегенерировался при клике
    if "wb_vendor_code" not in st.session_state:
        st.session_state["wb_vendor_code"] = f"WB-TSHIRT-{shortuuid.uuid()[:8].upper()}"
    
    wb_token = st.text_input("Введите ваш токен WB API:", value=Config.WB_API_TOKEN, type="password")
    vendor_code = st.text_input("Артикул товара (Vendor Code):", value=st.session_state["wb_vendor_code"])
    
    # Две новые переменные, которых не было в локальном scope шага 5:
    user_title = st.session_state.get("wb_title", "Название товара")
    user_description = st.session_state.get("wb_description", "Описание товара")
    dimensions_dict = {
        "length": int(st.session_state.get("dim_length", 40)),
        "width": int(st.session_state.get("dim_width", 30)),
        "height": int(st.session_state.get("dim_height", 2))
    }

    if st.button("📤 Создать карточку и загрузить на WB", disabled=not s3_ready):
        if not wb_token:
            st.warning("Пожалуйста, укажите токен ВБ API.")
        else:
            # Создается пустое черное текстовое окошко на экране
            log_container = st.code("Система запущена...\n", language="text")
            st.session_state["debug_logs"] = "" # Сброс логов

            def add_log(text: str, container=log_container):
                """Берет старый текст, добавляет к нему новую строчку и обновляет окошко на экране"""
                st.session_state["debug_logs"] = st.session_state.get("debug_logs", "") + text + "\n"
                container.code(st.session_state["debug_logs"], language="text")

            with st.spinner("Загрузка в облако и создание карточки WB..."):
                try:
                    # ---- ЭТАП 1: ЗАГРУЗКА В S3 ----
                    add_log("=== ЭТАП 1: Загрузка изображения в S3 ===")
                    filename = f"{vendor_code}.jpg"
                    add_log(f"Отправка файла '{filename}' в приватный бакет S3...")
                    
                    img_url = s3_service.upload_image(st.session_state.final_card, filename)
                    add_log("✅ Успешно загружено в S3!")
                    add_log(f"Сгенерирован временный URL (первые 50 симв.): {img_url[:50]}...")
                    
                    # ---- ЭТАП 2: СОЗДАНИЕ КАРТОЧКИ ВБ ----
                    add_log("\n=== ЭТАП 2: Отправка карточки в Wildberries ===")
                    add_log(f"Параметры: Артикул={vendor_code}, Название={user_title[:20]}...")
                    add_log("Отправка POST запроса на официальный эндпоинт контента WB...")
                    
                    # created, wb_response_text = WildberriesService.create_card(wb_token, vendor_code, user_title, user_description)
                    
                    created, wb_response_text = WildberriesService.create_card(
                        token=wb_token, 
                        vendor_code=vendor_code, 
                        title=user_title, 
                        description=user_description,
                        brand=st.session_state.get("wb_brand", "ИИ Тренды"),
                        size_val=st.session_state.get("wb_size", "42"),
                        density=st.session_state.get("wb_density", "180 г/кв.м"),
                        composition=st.session_state.get("wb_composition", "Хлопок 100%"),
                        dimensions=dimensions_dict
                    )
                    
                    add_log(f"HTTP Статус ответа ВБ движком curl_cffi:\n{wb_response_text}")

                    if created:
                        st.info("Номенклатура создается на серверах WB (это занимает до 1-2 минут)...")
                        
                        # ---- ЭТАП 3: ПРИВЯЗКА ФОТО ----
                        add_log("\n=== ЭТАП 3: Поиск nmID и привязка фото ===")
                        linked = WildberriesService.link_media(wb_token, vendor_code, img_url)
                        
                        if linked:
                            st.success(f"🎉 Карточка {vendor_code} успешно выгружена на WB с фото!")
                            # Очищаем артикул, чтобы при следующей генерации создался новый шаблон
                            del st.session_state["wb_vendor_code"]
                        else:
                            st.warning(
                                f"Товар создан! Но WB еще обрабатывает карточку. "
                                f"Вы можете загрузить фото вручную по этой ссылке (действует 7 дней):\n\n"
                                f"`{img_url}`"
                            )
                    else:
                        st.error("Ошибка при создании карточки в Wildberries API. Проверьте токен и формат данных.")
                except Exception as e:
                    add_log(f"\n❌ КРИТИЧЕСКОЕ ИСКЛЮЧЕНИЕ: {str(e)}")
                    st.error(f"Ошибка экспорта: {e}")
    
    # Финальная проверка доступности сервиса S3
    if not s3_ready:
        st.error("⚠️ S3 Сервис не настроен. Проверьте переменные окружения в .env файле.")

    # Local file download alternative
    buffered = BytesIO()
    st.session_state.final_card.convert("RGB").save(buffered, format="JPEG", quality=95)
    st.download_button(
        label="📥 Скачать готовую карточку на ПК",
        data=buffered.getvalue(),
        file_name=f"{vendor_code}.jpg",
        mime="image/jpeg"
    )