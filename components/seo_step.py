import streamlit as st
from i18n.translator import Translator
from services.ai_service import AIService

def render_seo_step(ai_settings: dict):
    provider_short = ai_settings["llm_provider"].split(" ")[0]
    shapes_map = Translator.shapes()
    shape_labels = list(shapes_map.keys())

    col_shape, col_btn = st.columns([2, 2])
    with col_shape:
        selected_shape_label = st.selectbox(
            Translator.t("seo_shape"),
            options=shape_labels,
            index=0,
            key="sb_shape_select",
            help=Translator.t("seo_shape_help")
        )
        # Сохраняем независимый от языка shape_id ("free", "arch", "circle" и т.д.)
        st.session_state["selected_shape_id"] = shapes_map[selected_shape_label]

    with col_btn:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button(Translator.t("seo_btn", prov=provider_short), use_container_width=True):
            with st.spinner(Translator.t("seo_spinner", prov=provider_short)):
                try:
                    data = AIService.generate_seo_content(
                        provider_name=ai_settings["llm_provider"],
                        api_key=ai_settings["llm_api_key"],
                        model=ai_settings["llm_model"],
                        base_url=ai_settings["llm_base_url"],
                        shape_id=st.session_state["selected_shape_id"],
                        lang=ai_settings.get("lang", "ru"),
                    )
                    st.session_state.current_prompt = data["prompt"]
                    st.session_state.wb_title = data["title"]
                    st.session_state.wb_description = data["description"]
                    st.success(Translator.t("seo_success"))
                except Exception as e:
                    st.error(str(e))

    st.subheader(Translator.t("seo_sub"))
    user_title = st.text_input(Translator.t("seo_title"), value=st.session_state.wb_title)
    user_description = st.text_area(Translator.t("seo_desc"), value=st.session_state.wb_description, height=120)
    user_prompt = st.text_area(Translator.t("seo_prompt"), value=st.session_state.current_prompt, height=80)

    st.session_state.wb_title = user_title
    st.session_state.wb_description = user_description
    st.session_state.current_prompt = user_prompt

    return user_title, user_description, user_prompt
