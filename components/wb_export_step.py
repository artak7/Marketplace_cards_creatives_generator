import streamlit as st
import shortuuid
from io import BytesIO
from config import Config
from i18n.translator import Translator
from services.wb_service import WildberriesService


def render_wb_export_step(s3_service, user_title, user_description):
    if not st.session_state.get("final_card"):
        return

    st.markdown("---")
    st.subheader(Translator.t("exp_sub"))

    s3_ready = s3_service is not None and s3_service.client is not None
    if not s3_ready:
        st.error(Translator.t("exp_s3_err"))

    _init_wb_session_states()

    wb_token = st.text_input(
        Translator.t("exp_wb_token"),
        value=Config.WB_API_TOKEN or "",
        type="password"
    )

    col_v, col_b = st.columns(2)
    with col_v:
        vendor_code = st.text_input(
            Translator.t("exp_vendor"),
            key="wb_vendor_code"
        )
    with col_b:
        barcode_input = st.text_input(
            Translator.t("exp_barcode"),
            key="wb_generated_barcode",
            help=Translator.t("exp_barcode_help")
        )

    final_title = st.session_state.get("wb_title") or user_title or Translator.t("exp_def_title")
    final_description = st.session_state.get("wb_description") or user_description or Translator.t("exp_def_desc")

    dimensions_dict = {
        "length": int(st.session_state.get("dim_length", 40)),
        "width": int(st.session_state.get("dim_width", 30)),
        "height": int(st.session_state.get("dim_height", 2))
    }

    _render_step_1_button(
        s3_service, s3_ready, wb_token, vendor_code,
        barcode_input, final_title, final_description, dimensions_dict
    )
    _render_step_2_panel(wb_token)
    _render_local_download_button(vendor_code)


def _init_wb_session_states():
    """Инициализирует переменные сессии для экспорта на WB."""
    defaults = {
        "wb_card_created": False,
        "wb_active_vendor": "",
        "wb_active_url": "",
        "weight": "300",
        "wb_tnved": "6109100000"
    }
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default

    if not st.session_state.get("wb_vendor_code"):
        st.session_state["wb_vendor_code"] = f"WB-TSHIRT-{shortuuid.uuid()[:8].upper()}"
    if not st.session_state.get("wb_generated_barcode"):
        st.session_state["wb_generated_barcode"] = WildberriesService.generate_ean13()


def _render_step_1_button(
    s3_service, s3_ready, wb_token, vendor_code,
    barcode_input, user_title, user_description, dimensions
):
    """Шаг 1: Загрузка изображения в S3 и создание черновика карточки в WB."""
    disabled = (not s3_ready) or st.session_state.wb_card_created

    if st.button(Translator.t("exp_step1_btn"), disabled=disabled):
        if not wb_token.strip():
            st.warning(Translator.t("exp_warn_token"))
            return
        if not WildberriesService.is_valid_ean13(barcode_input):
            st.error(Translator.t("exp_err_ean"))
            return

        log_container = st.empty()
        logs = []

        def add_log(text: str):
            logs.append(text)
            log_container.code("\n".join(logs), language="text")

        with st.spinner(Translator.t("exp_spinner_s1")):
            try:
                add_log(Translator.t("exp_log_s1_hdr"))
                filename = f"{vendor_code}.jpg"
                add_log(Translator.t("exp_log_s1_send", filename=filename))

                img_url = s3_service.upload_image(st.session_state.final_card, filename)
                add_log(Translator.t("exp_log_s1_ok"))

                add_log(Translator.t("exp_log_s2_hdr"))
                add_log(Translator.t("exp_log_s2_meta", vendor=vendor_code, barcode=barcode_input))

                created, wb_response_text = WildberriesService.create_card(
                    token=wb_token,
                    vendor_code=vendor_code,
                    title=user_title,
                    description=user_description,
                    brand=st.session_state.get("wb_brand", Translator.t("def_brand")),
                    size_val=st.session_state.get("wb_size", "42"),
                    density=st.session_state.get("wb_density", Translator.t("def_density")),
                    composition=st.session_state.get("wb_composition", Translator.t("def_comp")),
                    dimensions=dimensions,
                    barcode=barcode_input,
                    weight=st.session_state.get("weight", "300"),
                    tnved=st.session_state.get("wb_tnved", "6109100000")
                )

                add_log(Translator.t("exp_log_s2_resp", resp=wb_response_text))

                if created:
                    st.session_state.wb_card_created = True
                    st.session_state.wb_active_vendor = vendor_code
                    st.session_state.wb_active_url = img_url
                    st.success(Translator.t("exp_s1_ok"))
                    st.rerun()
                else:
                    st.error(Translator.t("exp_s1_err"))

            except Exception as e:
                add_log(Translator.t("exp_log_exc", err=e))
                st.error(Translator.t("exp_err_export", err=e))


def _render_step_2_panel(wb_token: str):
    """Шаг 2: Проверка создания номенклатуры (nmID) и привязка медиафайла."""
    if not st.session_state.wb_card_created:
        return

    st.markdown("---")
    st.subheader(Translator.t("exp_s2_sub"))
    st.info(Translator.t("exp_s2_info", vendor=st.session_state.wb_active_vendor))

    col_check, col_err, col_cancel = st.columns([2, 2, 1])

    with col_check:
        if st.button(Translator.t("exp_s2_check_btn"), use_container_width=True):
            with st.spinner(Translator.t("exp_s2_spinner")):
                nm_id, status_message = WildberriesService.check_nm_id_once(
                    token=wb_token,
                    vendor_code=st.session_state.wb_active_vendor
                )

                if nm_id == "ERROR_CARD":
                    st.error(Translator.t("exp_s2_rejected"))
                    st.error(Translator.t("exp_s2_reason", msg=status_message))
                elif nm_id:
                    st.success(Translator.t("exp_s2_created", nm_id=nm_id))

                    media_ok, media_msg = WildberriesService.upload_media_v3_direct(
                        token=wb_token,
                        nm_id=nm_id,
                        image_url=st.session_state.wb_active_url
                    )
                    if media_ok:
                        st.session_state.wb_card_created = False
                        st.session_state["wb_vendor_code"] = f"WB-TSHIRT-{shortuuid.uuid()[:8].upper()}"
                        st.session_state["wb_generated_barcode"] = WildberriesService.generate_ean13()
                        st.toast(Translator.t("exp_s2_media_ok"), icon="🌟")
                        st.rerun()
                    else:
                        st.error(f"Карточка создана, но WB отклонил привязку фото: {media_msg}")
                else:
                    st.warning(Translator.t("exp_s2_wait"))

    with col_err:
        if st.button(Translator.t("exp_s2_errlog_btn"), use_container_width=True):
            _show_wb_errors_log(wb_token)

    with col_cancel:
        if st.button(Translator.t("exp_s2_reset_btn"), use_container_width=True, help=Translator.t("exp_s2_reset_help")):
            st.session_state.wb_card_created = False
            st.rerun()


def _show_wb_errors_log(wb_token: str):
    """Запрашивает и безопасно отображает журнал ошибок валидации WB."""
    with st.spinner(Translator.t("exp_errlog_spinner")):
        success, result = WildberriesService.get_cards_errors(wb_token)
        if not success or not isinstance(result, dict):
            st.error(Translator.t("exp_errlog_conn", res=result))
            return

        data_obj = result.get("data", {})
        errors_list = []
        if isinstance(data_obj, dict):
            errors_list = data_obj.get("errorCards", data_obj.get("items", []))
        elif isinstance(data_obj, list):
            errors_list = data_obj

        has_real_errors = False
        for item in errors_list:
            if isinstance(item, dict):
                if "vendorCode" in item:
                    v_code = item.get("vendorCode")
                    raw_errors = item.get("errors", [])
                    if raw_errors:
                        has_real_errors = True
                        err_str = ", ".join(raw_errors) if isinstance(raw_errors, list) else str(raw_errors)
                        st.error(Translator.t("exp_errlog_item", vendor=v_code, err=err_str))
                else:
                    for key, val in item.items():
                        if "uuid" in str(key).lower() or "batch" in str(key).lower():
                            continue
                        if isinstance(val, list) and val:
                            has_real_errors = True
                            st.error(Translator.t("exp_errlog_item", vendor=key, err=", ".join(val)))
            elif isinstance(item, str) and item.lower() not in {"cursor", "items", "batchuuid"}:
                has_real_errors = True
                st.error(f"⚠️ {item}")

        if not has_real_errors:
            st.success(Translator.t("exp_errlog_ok"))


def _render_local_download_button(vendor_code: str):
    """Кнопка локального сохранения готовой карточки в JPEG."""
    st.markdown("---")
    buffered = BytesIO()
    st.session_state.final_card.convert("RGB").save(buffered, format="JPEG", quality=95)
    st.download_button(
        label=Translator.t("exp_dl_btn"),
        data=buffered.getvalue(),
        file_name=f"{vendor_code}.jpg",
        mime="image/jpeg"
    )