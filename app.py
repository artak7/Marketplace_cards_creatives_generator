import streamlit as st
from config import Config
from i18n.translator import Translator
from services.s3_service import S3Service
from components.auth_gate import check_app_access
from components.sidebar_settings import render_sidebar_settings
from components.seo_step import render_seo_step
from components.infographic_step import render_infographic_step
from components.render_step import render_generation_step
from components.wb_export_step import render_wb_export_step

if "ui_lang" not in st.session_state:
    st.session_state["ui_lang"] = "ru"

st.set_page_config(page_title=Translator.t("page_title"), layout="wide")

if not check_app_access():
    st.stop()

@st.cache_resource
def get_s3_service():
    return S3Service(
        key_id=Config.S3_ACCESS_KEY_ID,
        secret_key=Config.S3_SECRET_ACCESS_KEY,
        endpoint=Config.S3_ENDPOINT_URL,
        bucket_name=Config.S3_BUCKET_NAME,
        region=Config.S3_REGION
    )

s3_service = get_s3_service()
ai_settings = render_sidebar_settings()

st.title(Translator.t("app_title"))

for key, default in [
    ("clean_mockup", None),
    ("current_prompt", ""),
    ("wb_title", ""),
    ("wb_description", ""),
    ("b1_text", Translator.t("def_b1")),
    ("b2_text", Translator.t("def_b2")),
]:
    if key not in st.session_state:
        st.session_state[key] = default

user_title, user_description, user_prompt = render_seo_step(ai_settings)
badges = render_infographic_step()
render_generation_step(ai_settings, user_prompt, badges)
render_wb_export_step(s3_service, user_title, user_description)
