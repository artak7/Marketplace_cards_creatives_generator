import streamlit as st
from i18n.translator import Translator

def render_infographic_step():
    with st.expander(Translator.t("inf_expander")):
        colors_map = Translator.colors()
        color_options = list(colors_map.keys())
        templates_map = Translator.templates()
        template_options = list(templates_map.keys())

        st.markdown(Translator.t("inf_mockup_sub"))
        col_tpl, col_upload = st.columns(2)

        with col_tpl:
            selected_template_name = st.selectbox(
                Translator.t("inf_tpl_label"),
                options=template_options,
                index=0,
                key="inf_base_template",
                help=Translator.t("inf_tpl_help")
            )
            st.session_state["selected_base_template"] = templates_map[selected_template_name]

        with col_upload:
            uploaded_mockup = st.file_uploader(
                Translator.t("inf_upload_label"),
                type=["png", "jpg", "jpeg"],
                key="inf_custom_mockup",
                help=Translator.t("inf_upload_help")
            )
            st.session_state["user_custom_mockup"] = uploaded_mockup if uploaded_mockup is not None else None

        st.markdown("---")

        st.markdown(Translator.t("inf_badges_sub"))
        col1, col2 = st.columns(2)
        with col1:
            b1_enabled = st.checkbox(Translator.t("inf_b1_en"), value=True, key="inf_b1_en")
            b1_text = st.text_input(Translator.t("inf_b1_txt"), value=st.session_state.b1_text, key="inf_b1_txt")
            b1_color = st.selectbox(Translator.t("inf_b1_col"), color_options, index=0, key="inf_b1_col")
        with col2:
            b2_enabled = st.checkbox(Translator.t("inf_b2_en"), value=True, key="inf_b2_en")
            b2_text = st.text_input(Translator.t("inf_b2_txt"), value=st.session_state.b2_text, key="inf_b2_txt")
            b2_color = st.selectbox(Translator.t("inf_b2_col"), color_options, index=1, key="inf_b2_col")

        st.session_state.b1_text = b1_text
        st.session_state.b2_text = b2_text

        st.markdown("---")

        st.markdown(Translator.t("inf_wb_sub"))
        col_brand, col_size = st.columns(2)
        with col_brand:
            st.session_state["wb_brand"] = st.text_input(
                Translator.t("inf_brand"),
                value=st.session_state.get("wb_brand", Translator.t("def_brand")),
                key="inf_wb_brand"
            )
        with col_size:
            st.session_state["wb_size"] = st.text_input(
                Translator.t("inf_size"),
                value=st.session_state.get("wb_size", "42"),
                key="inf_wb_size"
            )

        col_density, col_composition = st.columns(2)
        with col_density:
            st.session_state["wb_density"] = st.text_input(
                Translator.t("inf_density"),
                value=st.session_state.get("wb_density", Translator.t("def_density")),
                key="inf_wb_density"
            )
        with col_composition:
            st.session_state["wb_composition"] = st.text_input(
                Translator.t("inf_comp"),
                value=st.session_state.get("wb_composition", Translator.t("def_comp")),
                key="inf_wb_comp"
            )

        st.markdown(Translator.t("inf_dim_sub"))
        col_l, col_w, col_h, col_weight = st.columns(4)
        with col_l:
            st.session_state["dim_length"] = st.number_input(Translator.t("inf_len"), min_value=1, max_value=100, value=st.session_state.get("dim_length", 40), key="inf_dim_l")
        with col_w:
            st.session_state["dim_width"] = st.number_input(Translator.t("inf_wid"), min_value=1, max_value=100, value=st.session_state.get("dim_width", 30), key="inf_dim_w")
        with col_h:
            st.session_state["dim_height"] = st.number_input(Translator.t("inf_hei"), min_value=1, max_value=100, value=st.session_state.get("dim_height", 2), key="inf_dim_h")
        with col_weight:
            st.session_state["weight"] = st.text_input(Translator.t("inf_weight"), value=st.session_state.get("weight", "300"), key="inf_weight")

        st.markdown(Translator.t("inf_cert_sub"))
        st.session_state["wb_tnved"] = st.text_input(
            Translator.t("inf_tnved"),
            value=st.session_state.get("wb_tnved", "6109100000"),
            key="inf_tnved",
            help=Translator.t("inf_tnved_help")
        )

    return [
        {"enabled": b1_enabled, "text": b1_text, "color": colors_map[b1_color]},
        {"enabled": b2_enabled, "text": b2_text, "color": colors_map[b2_color]},
    ]
