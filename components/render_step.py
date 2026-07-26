import streamlit as st
from services.image_service import ImageService

def render_generation_step(ai_service, user_prompt, badges):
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
                    custom_mockup = st.session_state.get("user_custom_mockup")
                    if custom_mockup is not None:
                        mockup = ImageService.create_mockup(custom_mockup, print_img)
                    else:
                        mockup = ImageService.create_mockup("tshirt_base_grey.png", print_img)
                    
                    st.session_state.clean_mockup = mockup
                    
                    # 3. Apply infographic labels
                    # badges = [
                    #     {"enabled": b1_enabled, "text": b1_text, "color": Config.COLOR_MAP[b1_color]},
                    #     {"enabled": b2_enabled, "text": b2_text, "color": Config.COLOR_MAP[b2_color]}
                    # ]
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
