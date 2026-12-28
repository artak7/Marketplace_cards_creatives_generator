import hmac
import streamlit as st
from config import Config
from i18n.translator import Translator

def check_app_access() -> bool:
    """Проверяет пароль доступа к приложению, если задан APP_PASSWORD."""
    expected_password = Config.APP_PASSWORD
    if not expected_password:
        return True

    if st.session_state.get("is_authenticated"):
        return True

    lang = Translator.get_lang()
    col_l, col_main, col_r = st.columns([1, 2, 1])

    with col_main:
        st.radio(
            "🌐 Язык / Language",
            options=["ru", "en"],
            index=0 if lang == "ru" else 1,
            format_func=lambda code: "🇷🇺 Русский" if code == "ru" else "🇬🇧 English",
            horizontal=True,
            key="auth_lang_radio",
            on_change=lambda: st.session_state.update({"ui_lang": st.session_state["auth_lang_radio"]}),
        )
        lang = Translator.get_lang()

        st.title("🔒 Доступ ограничен" if lang == "ru" else "🔒 Restricted Access")
        st.info(
            "Введите пароль доступа для работы с генератором и API-ключами."
            if lang == "ru"
            else "Enter the access password to use the generator and API keys."
        )

        with st.form("auth_form", clear_on_submit=False):
            pwd_input = st.text_input(
                "🔑 Пароль:" if lang == "ru" else "🔑 Password:",
                type="password"
            )
            submitted = st.form_submit_button(
                "Войти" if lang == "ru" else "Sign In",
                use_container_width=True
            )

            if submitted:
                if hmac.compare_digest(pwd_input, expected_password):
                    st.session_state["is_authenticated"] = True
                    st.rerun()
                else:
                    st.error("❌ Неверный пароль." if lang == "ru" else "❌ Incorrect password.")

    return False
