import streamlit as st
from config import Config
from services.ai_service import AIService
from services.s3_service import S3Service


# Импортируем наши новые UI-компоненты
from components.seo_step import render_seo_step
from components.infographic_step import render_infographic_step
from components.render_step import render_generation_step
from components.wb_export_step import render_wb_export_step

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

# State setups
for key, default in [
    ("clean_mockup", None), ("current_prompt", ""), ("wb_title", ""), 
    ("wb_description", ""), ("b1_text", "100% ХЛОПОК"), ("b2_text", "OVERSIZE КРОЙ")
]:
    if key not in st.session_state:
        st.session_state[key] = default

# Component steps
user_title, user_description, user_prompt = render_seo_step(ai_service)
badges = render_infographic_step()
render_generation_step(ai_service, user_prompt, badges)
render_wb_export_step(s3_service, user_title, user_description)