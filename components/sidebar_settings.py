import streamlit as st
from config import Config
from i18n.translator import Translator

@st.cache_data(ttl=600, show_spinner=False)
def _get_cached_openrouter_models() -> list[str]:
    return Config.fetch_openrouter_free_models()

@st.cache_data(ttl=600, show_spinner=False)
def _get_cached_groq_models(api_key: str) -> list[str]:
    return Config.fetch_groq_models(api_key)

def _on_language_change():
    new_lang = st.session_state["sb_lang_radio"]
    st.session_state["ui_lang"] = new_lang
    other_lang = "en" if new_lang == "ru" else "ru"

    for idx, key in enumerate(["b1_text", "b2_text"], start=1):
        old_def = Translator.TRANSLATIONS[other_lang][f"def_b{idx}"]
        new_def = Translator.TRANSLATIONS[new_lang][f"def_b{idx}"]
        if st.session_state.get(key) in (None, "", old_def):
            st.session_state[key] = new_def

def render_sidebar_settings() -> dict:
    with st.sidebar:
        lang_options = ["ru", "en"]
        current_lang = Translator.get_lang()
        current_lang_idx = lang_options.index(current_lang) if current_lang in lang_options else 0

        st.radio(
            Translator.t("lang_label"),
            options=lang_options,
            index=current_lang_idx,
            format_func=lambda code: "🇷🇺 Русский" if code == "ru" else "🇬🇧 English",
            horizontal=True,
            key="sb_lang_radio",
            on_change=_on_language_change,
        )
        st.markdown("---")
        st.header(Translator.t("sb_header"))

        # --- 1. Выбор текстового провайдера ---
        st.subheader(Translator.t("sb_llm_sub"))
        llm_ids = list(Config.LLM_PROVIDERS.keys())
        default_llm_idx = llm_ids.index("groq") if "groq" in llm_ids else 0
        active_lang = Translator.get_lang()

        provider_id = st.selectbox(
            Translator.t("sb_llm_prov"),
            options=llm_ids,
            index=default_llm_idx,
            format_func=lambda pid: Translator.llm_provider_label(pid, lang=active_lang),
            key="sb_llm_provider"
        )
        llm_cfg = Config.LLM_PROVIDERS[provider_id]
        llm_label = Translator.llm_provider_label(provider_id)

        if provider_id == "custom":
            llm_base_url = st.text_input(Translator.t("sb_llm_url"), key="sb_llm_custom_url")
            llm_model = st.text_input(Translator.t("sb_llm_custom_model"), key="sb_llm_custom_model")
            llm_api_key = st.text_input(Translator.t("sb_llm_custom_key"), type="password", key="sb_llm_custom_key")
        else:
            llm_base_url = Config.get_llm_base_url(provider_id)
            env_llm_key = getattr(Config, llm_cfg["env_key"], "")
            current_key = st.session_state.get(f"sb_llm_key_{provider_id}", env_llm_key)

            if provider_id == "openrouter":
                models_list = _get_cached_openrouter_models()
            elif provider_id == "groq":
                models_list = _get_cached_groq_models(current_key)
            else:
                models_list = llm_cfg["models"]

            llm_model = st.selectbox(
                Translator.t("sb_llm_model"),
                options=models_list,
                index=0,
                key=f"sb_llm_model_{provider_id}"
            )
            llm_api_key = st.text_input(
                Translator.t("sb_llm_key_fmt", env=llm_cfg["env_key"]),
                value=env_llm_key,
                type="password",
                key=f"sb_llm_key_{provider_id}"
            )

        st.markdown("---")

        # --- 2. Выбор генератора изображений ---
        st.subheader(Translator.t("sb_img_sub"))
        img_ids = list(Config.IMAGE_PROVIDERS.keys())
        default_img_idx = img_ids.index("cloudflare") if "cloudflare" in img_ids else 0

        img_id = st.selectbox(
            Translator.t("sb_img_prov"),
            options=img_ids,
            index=default_img_idx,
            format_func=Translator.img_provider_label,
            key="sb_img_provider"
        )
        img_cfg = Config.IMAGE_PROVIDERS[img_id]
        img_label = Translator.img_provider_label(img_id)

        img_model = st.selectbox(
            Translator.t("sb_img_model"),
            options=img_cfg["models"],
            index=0,
            key=f"sb_img_model_{img_id}"
        )

        img_credentials = {}
        if img_id == "huggingface":
            img_credentials["hf_token"] = st.text_input(
                "Hugging Face Token (HF_TOKEN):",
                value=Config.HF_TOKEN,
                type="password",
                key="sb_img_hf_token"
            )
        elif img_id == "cloudflare":
            img_credentials["cf_account_id"] = st.text_input(
                "Cloudflare Account ID:",
                value=Config.CF_ACCOUNT_ID,
                type="password",
                key="sb_img_cf_id"
            )
            img_credentials["cf_api_token"] = st.text_input(
                "Cloudflare API Token:",
                value=Config.CF_API_TOKEN,
                type="password",
                key="sb_img_cf_token"
            )
        elif img_id == "fal":
            img_credentials["fal_key"] = st.text_input(
                "Fal.ai API Key:",
                value=Config.FAL_KEY,
                type="password",
                key="sb_img_fal_key"
            )

        return {
            "llm_provider_id": provider_id,
            "llm_provider": llm_label,
            "llm_base_url": llm_base_url,
            "llm_model": llm_model,
            "llm_api_key": llm_api_key,
            "img_provider_id": img_id,
            "img_provider": img_label,
            "img_model": img_model,
            "img_credentials": img_credentials,
            "lang": Translator.get_lang(),
        }