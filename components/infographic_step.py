import streamlit as st
from config import Config

def render_infographic_step():
    # 🎨 STEP 3: Badge Adjustments & WB Characteristics
    with st.expander("🎨 Настройка инфографики и параметров WB"):
        color_options = list(Config.COLOR_MAP.keys())

        st.markdown("##### 👕 Кастомный мокап товара (Опционально)")
        uploaded_mockup = st.file_uploader(
            "Загрузите свой базовый мокап (PNG/JPG):", 
            type=["png", "jpg", "jpeg"],
            help="Если оставить поле пустым, будет использован стандартный серый шаблон футболки."
        )
        if uploaded_mockup is not None:
            st.session_state["user_custom_mockup"] = uploaded_mockup
        else:
            st.session_state["user_custom_mockup"] = None

        st.markdown("---")
        # Дальше идет ваш старый код: st.markdown("##### 🏷 Визуальные плашки на фото")...

        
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
            st.session_state["wb_brand"] = st.text_input("Бренд (Brand):", value=st.session_state.get("wb_brand", "Нет бренда"))
        with col_size:
            st.session_state["wb_size"] = st.text_input("Размер (Size):", value=st.session_state.get("wb_size", "42"), help="Tech и WB размер совпадут")
            
        col_density, col_composition = st.columns(2)
        with col_density:
            st.session_state["wb_density"] = st.text_input("Плотность ткани:", value=st.session_state.get("wb_density", "180 г/кв.м"))
        with col_composition:
            st.session_state["wb_composition"] = st.text_input("Состав:", value=st.session_state.get("wb_composition", "Хлопок 100%"))
            
        st.markdown("##### 📦 Габариты и вес упаковки")
        col_l, col_w, col_h, col_weight = st.columns(4)
        with col_l:
            st.session_state["dim_length"] = st.number_input("Длина (см):", min_value=1, max_value=100, value=st.session_state.get("dim_length", 40))
        with col_w:
            st.session_state["dim_width"] = st.number_input("Ширина (см):", min_value=1, max_value=100, value=st.session_state.get("dim_width", 30))
        with col_h:
            st.session_state["dim_height"] = st.number_input("Высота (см):", min_value=1, max_value=100, value=st.session_state.get("dim_height", 2))
        with col_weight:
            st.session_state["weight"] = st.text_input("Вес упаковки (г):", value=st.session_state.get("weight", "300"), help="Укажите вес товара вместе с упаковкой в граммах")

        st.markdown("##### 📄 Сертификация и маркировка")
        st.session_state["wb_tnved"] = st.text_input(
            "Код ТН ВЭД:", 
            value=st.session_state.get("wb_tnved", "6109100000"), 
            help="6109100000 — для хлопковых футболок. Обязательно для Честного Знака!"
        )
    # Формируем и возвращаем собранные данные обратно
    badges = [
        {"enabled": b1_enabled, "text": b1_text, "color": Config.COLOR_MAP[b1_color]},
        {"enabled": b2_enabled, "text": b2_text, "color": Config.COLOR_MAP[b2_color]}
    ]
    return badges