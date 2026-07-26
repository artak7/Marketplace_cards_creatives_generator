import streamlit as st
import shortuuid
from io import BytesIO
from config import Config
from services.wb_service import WildberriesService



def render_wb_export_step(s3_service, user_title, user_description):
    if "final_card" not in st.session_state or not st.session_state.final_card:
        return
    st.markdown("---")
    st.subheader("📦 Экспорт карточки на Wildberries (Официальный API v2/v3)")

    # 1. Защита: проверяем, инициализирован ли s3_service
    s3_ready = s3_service is not None
    if not s3_ready:
        st.error("⚠️ S3 Сервис не настроен. Проверьте переменные окружения в .env файле.")

    # 1. Инициализация состояний сессии
    _init_wb_session_states()

    # 2. Рендеринг инпутов токена, артикула и баркода
    wb_token = st.text_input("Введите ваш токен WB API (с правами Контент):", value=Config.WB_API_TOKEN, type="password")
        
    col_v, col_b = st.columns(2)
    with col_v:
        vendor_code = st.text_input("Артикул товара (Vendor Code):", value=st.session_state["wb_vendor_code"])
    with col_b:
        barcode_input = st.text_input(
            "Штрихкод товара (EAN-13):", 
            value=st.session_state.wb_generated_barcode,
            help="Вы можете ввести свой штрихкод или оставить автоматически сгенерированный системой."
        )

    # Константы данных, подготовленные из прошлых шагов
    user_title = st.session_state.get("wb_title", "Название товара")
    user_description = st.session_state.get("wb_description", "Описание товара")

    dimensions_dict = {
        "length": int(st.session_state.get("dim_length", 40)),
        "width": int(st.session_state.get("dim_width", 30)),
        "height": int(st.session_state.get("dim_height", 2))
    }

    # 3. Вызов подкомпонента Кнопки 1 (Создание карточки)
    _render_step_1_button(s3_service, wb_token, vendor_code, barcode_input, user_title, user_description, dimensions_dict)

    # 4. Вызов подкомпонента Панели 2 (Опрос статуса и привязка медиафайла)
    _render_step_2_panel(wb_token)

    # 5. Вызов подкомпонента скачивания файла на жесткий диск
    _render_local_download_button(vendor_code)

def _init_wb_session_states():
    """Инициализирует все переменные сессии, необходимые для экспорта на WB."""  
    for key, default in [
        ("wb_card_created", False),
        ("wb_active_vendor", ""), 
        ("wb_active_url", ""),
        ("wb_generated_barcode", ""),
        # ("wb_vendor_code", ""),
        # ("wb_title", ""),
        # ("wb_description", ""),
        # ("wb_brand", "Нет бренда"),
        # ("wb_size", "42"),
        # ("wb_density", "180 г/кв.м"),
        # ("wb_composition", "Хлопок 100%"),
        # ("dim_length", 40),
        # ("dim_width", 30),
        # ("dim_height", 2),
        ("weight", "300"),
        ("wb_tnved", "6109100000")
    ]:
        if key not in st.session_state:
            st.session_state[key] = default
    # Генерируем базовый артикул и баркод один раз, пока сессия пуста
    if "wb_vendor_code" not in st.session_state:
        st.session_state["wb_vendor_code"] = f"WB-TSHIRT-{shortuuid.uuid()[:8].upper()}"
    if not st.session_state.wb_generated_barcode:
        st.session_state.wb_generated_barcode = WildberriesService.generate_ean13()

def _render_step_1_button(s3_service, wb_token, vendor_code, barcode_input, user_title, user_description, dimensions):
    """Отрисовывает Кнопку 1 (Шаг 1) и обрабатывает S3 загрузку + создание JSON карточки."""
    s3_ready = s3_service is not None

    if st.button("📤 Шаг 1: Создать карточку на WB", disabled=not s3_ready or st.session_state.wb_card_created):
        if not wb_token:
            st.warning("Пожалуйста, укажите токен ВБ API.")
        elif not WildberriesService.is_valid_ean13(barcode_input):
            st.error("❌ Введен некорректный штрихкод! Он должен состоять строго из 13 цифр и соответствовать контрольной сумме EAN-13.")
        else:
            log_container = st.code("Инициализация выгрузки...\n", language="text")
            st.session_state["debug_logs"] = ""

            def add_log(text: str, container=log_container):
                st.session_state["debug_logs"] = st.session_state.get("debug_logs", "") + text + "\n"
                container.code(st.session_state["debug_logs"], language="text")

            with st.spinner("Загрузка в облако и отправка на WB..."):
                try:
                    # ---- ЭТАП 1: ЗАГРУЗКА В S3 ----
                    add_log("=== ЭТАП 1: Загрузка изображения в S3 ===")
                    filename = f"{vendor_code}.jpg"
                    add_log(f"Отправка файла '{filename}' в бакет S3...")
                    
                    img_url = s3_service.upload_image(st.session_state.final_card, filename)
                    add_log("✅ Изображение успешно сохранено в облаке!")
                    
                    # ---- ЭТАП 2: ОТПРАВКА СТРУКТУРЫ JSON НА WB ----
                    add_log("\n=== ЭТАП 2: Отправка JSON-карточки в Wildberries ===")
                    add_log(f"Передаем параметры: Артикул={vendor_code}, Штрихкод={barcode_input}")
                    
                    created, wb_response_text = WildberriesService.create_card(
                        token=wb_token, 
                        vendor_code=vendor_code, 
                        title=user_title, 
                        description=user_description,
                        brand=st.session_state.get("wb_brand", "Нет бренда"),
                        size_val=st.session_state.get("wb_size", "42"),
                        density=st.session_state.get("wb_density", "180 г/кв.м"),
                        composition=st.session_state.get("wb_composition", "Хлопок 100%"),
                        dimensions=dimensions,
                        barcode=barcode_input, # Передаем валидированный штрихкod
                        weight=st.session_state.get("weight", "300"),
                        tnved=st.session_state.get("wb_tnved", "6109100000")
                    )

                    add_log(f"HTTP Код и ответ от API WB:\n{wb_response_text}")

                    if created:
                        # Фиксируем статус успеха в сессии для разблокировки Шага 2
                        st.session_state.wb_card_created = True
                        st.session_state.wb_active_vendor = vendor_code
                        st.session_state.wb_active_url = img_url
                        st.success("✅ Запрос на создание принят Wildberries! Пакет успешно доставлен в систему.")
                        st.rerun() # Перезагружаем интерфейс для отрисовки Шага 2
                    else:
                        st.error("Ошибка при создании карточки. Внимательно изучите логи ответа WB выше.")
                        
                except Exception as e:
                    add_log(f"\n❌ КРИТИЧЕСКОЕ ИСКЛЮЧЕНИЕ: {str(e)}")
                    st.error(f"Ошибка экспорта: {e}")

def _render_step_2_panel(wb_token):
    """Отрисовывает интерфейс Шага 2 для проверки статуса и привязки изображений."""   
    if not st.session_state.wb_card_created:
        return

    st.markdown("---")
    st.subheader("🖼️ Шаг 2: Статус карточки и привязка медиа")
    st.info(f"Выгруженный артикул: `{st.session_state.wb_active_vendor}`. Роботы WB обрабатывают его прямо сейчас.")
        
    col_check, col_err = st.columns(2)
        
    with col_check:
        if st.button("🔄 Проверить статус карточки и привязать фото"):
            with st.spinner("Проверяем базу ЛК Wildberries..."):
                # Вызываем атомарный метод без внутренних time.sleep()
                nm_id, status_message = WildberriesService.check_nm_id_once(
                    token=wb_token, 
                        vendor_code=st.session_state.wb_active_vendor
                    )
                    
                if nm_id == "ERROR_CARD":
                    st.error(f"❌ Карточка отклонена маркетплейсом из-за ошибок в данных!")
                    st.error(f"Причина от WB: {status_message}")
                elif nm_id:
                    st.success(f"🎉 Карточка успешно найдена! Номенклатура (nmID): {nm_id}")
                    
                    # Делаем прямую привязку по API v3
                    media_ok = WildberriesService.upload_media_v3_direct(
                        token=wb_token,
                        nm_id=nm_id,
                        image_url=st.session_state.wb_active_url
                    )
                    if media_ok:
                        st.success("🌟 Ура! Сгенерированная карточка успешно отправлена на привязку к номенклатуре!")
                        # Сбрасываем флаг, чтобы можно было создавать новые товары
                        st.session_state.wb_card_created = False
                        # Обновляем случайные артикулы для следующего захода
                        del st.session_state["wb_vendor_code"]
                        st.session_state.wb_generated_barcode = WildberriesService.generate_ean13()
                    else:
                        st.error("Карточка создана, но WB отклонил привязку ссылки. Убедитесь, что S3 бакет публичный.")
                else:
                    st.warning("⏳ Карточка еще находится в очереди на обработку на серверах WB. Подождите 15-30 секунд и нажмите кнопку снова.")
    
    with col_err:
        # А это ваша кнопка проверки скрытых ошибок, вынесенная в безопасную зону!
        if st.button("🔍 Вывести сырой список ошибок API WB"):
            with st.spinner("Запрашиваем журнал ошибок..."):
                success, result = WildberriesService.get_cards_errors(wb_token)
                if success and isinstance(result, dict):
                    # Спускаемся в структуру данных WB: data -> errorCards
                    data_obj = result.get("data", {})
                    
                    # WB в разных версиях API может возвращать ключ errorCards или items
                    errors_list = []
                    if isinstance(data_obj, dict):
                        errors_list = data_obj.get("errorCards", data_obj.get("items", []))
                    elif isinstance(data_obj, list):
                        errors_list = data_obj

                    if not errors_list:
                        st.success("В логах критических ошибок WB чисто!")
                    else:
                        st.warning(f"Найдено карточек с ошибками валидации: {len(errors_list)}")
                        for item in errors_list:
                           # ЗАЩИТА: Если WB прислал элемент как словарь (объект)
                            if isinstance(item, dict):
                                # WB присылает ошибки как словарь {vendorCode: [список_ошибок]} или объект с ключами
                                # 1. Проверяем стандартный формат объекта ошибки
                                if "vendorCode" in item:
                                    v_code = item.get("vendorCode")
                                    raw_errors = item.get("errors", ["Ошибка спецификации"])
                                    if raw_errors:
                                        has_real_errors = True
                                        st.error(f"Артикул: **{v_code}** -> {', '.join(raw_errors)}")
                                    # e_text = ", ".join(raw_errors) if isinstance(raw_errors, list) else str(raw_errors)
                                # 2. Обрабатываем формат словаря-карты { 'артикул': ['ошибки'] }
                                else:
                                    # # Обработка формата { 'АРТИКУЛ': ['ТЕКСТ_ОШИБКИ'] }
                                    # keys = list(item.keys())
                                    # v_code = keys[0] if keys else "Неизвестный артикул"
                                    # raw_errors = item[v_code]
                                    # e_text = ", ".join(raw_errors) if isinstance(raw_errors, list) else str(raw_errors)
                                    for key, val in item.items():
                                        # Игнорируем технические системные uuid и batchUUID от WB
                                        if "uuid" in str(key).lower() or "batch" in str(key).lower():
                                            continue
                                        if isinstance(val, list) and val:
                                            has_real_errors = True
                                            st.error(f"Артикул: **{key}** -> {', '.join(val)}")
                                            
                            elif isinstance(item, str):
                                # Игнорируем строки, если это технические ключи пагинации cursor/items
                                if item.lower() in ["cursor", "items", "batchuuid"]:
                                    continue
                                has_real_errors = True
                                st.error(f"⚠️ Текст ошибки: {item}")
                        
                        # Если в списке были только технические UUID задач без описания ошибок
                        if not has_real_errors:
                            st.success("🎉 Все отправленные пакеты приняты! Ошибок валидации в ЛК WB не обнаружено.")
                else:
                    st.error(f"Ошибка соединения: {result}")

            if st.button("❌ Отменить текущую сессию выгрузки"):
                st.session_state.wb_card_created = False
                st.rerun()

def _render_local_download_button(vendor_code):
    """Отрисовывает стандартную кнопку для скачивания JPEG файла на компьютер."""
    st.markdown("---")
    # Local file download alternative
    buffered = BytesIO()
    st.session_state.final_card.convert("RGB").save(buffered, format="JPEG", quality=95)
    st.download_button(
        label="📥 Скачать готовую карточку на ПК",
        data=buffered.getvalue(),
        file_name=f"{vendor_code}.jpg",
        mime="image/jpeg"
    )
  