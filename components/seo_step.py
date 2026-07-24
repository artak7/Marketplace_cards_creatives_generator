import streamlit as st
from config import Config

def render_seo_step(ai_service):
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

    return user_title, user_description, user_prompt