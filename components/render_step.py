import streamlit as st
import shortuuid
from i18n.translator import Translator
from services.ai_service import AIService
from services.image_service import ImageService
from services.wb_service import WildberriesService


def render_generation_step(ai_settings: dict, user_prompt: str, badges: list):
    img_provider_short = ai_settings["img_provider"].split(" ")[0]
    has_existing_print = st.session_state.get("print_img") is not None

    col_btn1, col_btn2 = st.columns([2, 2])

    with col_btn1:
        generate_clicked = st.button(
            Translator.t("ren_btn_gen", prov=img_provider_short),
            use_container_width=True
        )

    with col_btn2:
        reapply_clicked = st.button(
            Translator.t("ren_btn_reapply"),
            disabled=not has_existing_print,
            help=Translator.t("ren_reapply_help"),
            use_container_width=True
        )

    if generate_clicked:
        if not user_prompt.strip():
            st.warning(Translator.t("ren_warn_empty"))
        else:
            with st.spinner(Translator.t("ren_spinner", prov=img_provider_short)):
                try:
                    print_img = AIService.generate_print_image(
                        provider_id=ai_settings["img_provider_id"],
                        prompt=user_prompt,
                        model=ai_settings["img_model"],
                        credentials=ai_settings["img_credentials"],
                        lang=ai_settings.get("lang", "ru"),
                    )

                    st.session_state.print_img = print_img
                    # Сбрасываем состояние выгрузки для новой карточки и выдаём свежий артикул
                    st.session_state.wb_card_created = False
                    st.session_state["wb_vendor_code"] = f"WB-TSHIRT-{shortuuid.uuid()[:8].upper()}"
                    st.session_state["wb_generated_barcode"] = WildberriesService.generate_ean13()
                    _compose_and_save_card(print_img, badges)
                    st.rerun()
                except Exception as e:
                    st.error(Translator.t("ren_err_gen", err=e))

    if reapply_clicked and has_existing_print:
        try:
            _compose_and_save_card(st.session_state.print_img, badges)
            st.rerun()
        except Exception as e:
            st.error(Translator.t("ren_err_reapply", err=e))

    if st.session_state.get("final_card"):
        c1, c2 = st.columns(2)
        with c1:
            if st.session_state.get("print_img"):
                st.image(st.session_state.print_img, caption=Translator.t("ren_cap_print"), use_container_width=True)
        with c2:
            st.image(st.session_state.final_card, caption=Translator.t("ren_cap_final"), use_container_width=True)

def _compose_and_save_card(print_img, badges: list):
    """Накладывает принт с выбранной формой на мокап и применяет актуальные плашки."""
    custom_mockup = st.session_state.get("user_custom_mockup")
    default_template = st.session_state.get("selected_base_template", "tshirt_base_grey.png")
    base_source = custom_mockup if custom_mockup is not None else default_template

    shape_id = st.session_state.get("selected_shape_id", "free")
    mockup = ImageService.create_mockup(
        base_source,
        print_img,
        shape_id=shape_id,
        lang=Translator.get_lang(),
    )
    st.session_state.clean_mockup = mockup

    final_card = ImageService.apply_infographics(mockup, badges)
    st.session_state.final_card = final_card
