import os
import requests
from dotenv import load_dotenv

load_dotenv()

class Config:
    # LLM API Keys
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    LLM_ROUTER_API_KEY = os.getenv("LLM_ROUTER_API_KEY", "")
    ROUTERAI_API_KEY = os.getenv("ROUTERAI_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

    # Image API Keys
    HF_TOKEN = os.getenv("HF_TOKEN", "")
    CF_ACCOUNT_ID = os.getenv("CF_ACCOUNT_ID", "")
    CF_API_TOKEN = os.getenv("CF_API_TOKEN", "")
    FAL_KEY = os.getenv("FAL_KEY", "")
    APP_PASSWORD = os.getenv("APP_PASSWORD", "")


    # Wildberries
    WB_API_TOKEN = os.getenv("WB_API_TOKEN", "")

    # S3 Cloud Storage
    S3_ACCESS_KEY_ID = os.getenv("S3_ACCESS_KEY_ID", "")
    S3_SECRET_ACCESS_KEY = os.getenv("S3_SECRET_ACCESS_KEY", "")
    S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "")
    S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "")
    S3_REGION = os.getenv("S3_REGION", "us-east-1")

    # Реестр текстовых провайдеров (ключи — языконезависимые ID)
    LLM_PROVIDERS = {
        "groq": {
            "label": {
                "ru": "Groq (Быстрый)",
                "en": "Groq (Ultra Fast)"
            },
            "host": "api" + ".groq.com",
            "segments": ["openai", "v1"],
            "models": [
                "openai/gpt-oss-120b",
                "openai/gpt-oss-20b",
                "qwen/qwen3.8-27b"
            ],
            "env_key": "GROQ_API_KEY"
        },
        "openrouter": {
            "label": {
                "ru": "OpenRouter (Бесплатные :free модели)",
                "en": "OpenRouter (Free :free Models)"
            },
            "host": "openrouter.ai",
            "segments": ["api", "v1"],
            "models": [
                "openrouter/free",
                "google/gemma-4-31b-it:free",
                "google/gemma-4-26b-a4b-it:free"
            ],
            "env_key": "OPENROUTER_API_KEY"
        },
        "routerai": {
            "label": {
                "ru": "RouterAI (РФ без VPN / Стартовый бонус)",
                "en": "RouterAI (Direct Access / Starter Bonus)"
            },
            "host": "routerai.ru",
            "segments": ["api", "v1"],
            "models": [
                "deepseek/deepseek-chat",
                "qwen/qwen-2.5-72b-instruct",
                "google/gemini-2.0-flash-001",
                "openai/gpt-4o-mini"
            ],
            "env_key": "ROUTERAI_API_KEY"
        },
        "llm_router": {
            "label": {
                "ru": "LLM Router (Скидка 50% / Оплата РФ и СБП)",
                "en": "LLM Router (50% Off / Multi-Model)"
            },
            "host": "llm-router.org",
            "segments": ["v1"],
            "models": [
                "deepseek-v4-flash",
                "gemini-3-flash",
                "claude-sonnet-5.5",
                "gpt-6.2-sol"
            ],
            "env_key": "LLM_ROUTER_API_KEY"
        },
        "gemini": {
            "label": {
                "ru": "Google Gemini (OpenAI API)",
                "en": "Google Gemini (OpenAI API)"
            },
            "host": "generativelanguage" + ".googleapis.com",
            "segments": ["v1beta", "openai"],
            "models": [
                "gemini-2.5-flash",
                "gemini-3-flash"
            ],
            "env_key": "GEMINI_API_KEY"
        },
        "custom": {
            "label": {
                "ru": "Свой OpenAI-совместимый Endpoint",
                "en": "Custom OpenAI-Compatible Endpoint"
            },
            "host": "",
            "segments": [],
            "models": [],
            "env_key": ""
        }
    }

    # Реестр графических провайдеров (ключи — языконезависимые ID)
    IMAGE_PROVIDERS = {
        "cloudflare": {
            "label": {
                "ru": "Cloudflare Workers AI (Бесплатный лимит / Flux)",
                "en": "Cloudflare Workers AI (Free Tier / Flux)"
            },
            "requires_key": True,
            "models": ["@cf/black-forest-labs/flux-1-schnell"]
        },
        "huggingface": {
            "label": {
                "ru": "Hugging Face (Бесплатный токен / Flux)",
                "en": "Hugging Face (Free Token / Flux)"
            },
            "requires_key": True,
            "models": [
                "black-forest-labs/FLUX.1-schnell",
                "black-forest-labs/FLUX.1-dev",
                "Qwen/Qwen-Image"
            ]
        },
        "pollinations": {
            "label": {
                "ru": "Pollinations.ai (Бесплатно без ключа / Flux)",
                "en": "Pollinations.ai (Free No-Key / Flux)"
            },
            "requires_key": False,
            "models": ["flux", "flux-realism", "turbo"]
        },
        "fal": {
            "label": {
                "ru": "Fal.ai (Топ качество и текст: Ideogram / Recraft)",
                "en": "Fal.ai (Top Quality & Text: Ideogram / Recraft)"
            },
            "requires_key": True,
            "models": [
                "fal-ai/ideogram/v2",
                "fal-ai/recraft-v3",
                "fal-ai/flux/dev"
            ]
        }
    }

    @classmethod
    def get_llm_base_url(cls, provider_id: str) -> str:
        cfg = cls.LLM_PROVIDERS[provider_id]
        if not cfg["host"]:
            return ""
        slash = chr(47)
        path = slash.join(cfg["segments"])
        return "https:" + slash + slash + cfg["host"] + slash + path

    @classmethod
    def fetch_openrouter_free_models(cls) -> list[str]:
        fallback = cls.LLM_PROVIDERS["openrouter"]["models"]
        try:
            slash = chr(47)
            url = "https:" + slash + slash + "openrouter.ai" + slash + "api" + slash + "v1" + slash + "models"
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                models = res.json().get("data", [])
                free_ids = [
                    m["id"] for m in models
                    if str(m.get("pricing", {}).get("prompt", "1")) == "0"
                    and str(m.get("pricing", {}).get("completion", "1")) == "0"
                    and "audio" not in m["id"].lower()
                    and "respan" not in m["id"].lower()
                ]
                if free_ids:
                    return ["openrouter/free"] + sorted(free_ids)
        except Exception:
            pass
        return fallback

    @classmethod
    def fetch_groq_models(cls, api_key: str) -> list[str]:
        fallback = cls.LLM_PROVIDERS["groq"]["models"]
        if not api_key:
            return fallback
        try:
            slash = chr(47)
            url = "https:" + slash + slash + "api" + ".groq.com" + slash + "openai" + slash + "v1" + slash + "models"
            res = requests.get(url, headers={"Authorization": f"Bearer {api_key}"}, timeout=5)
            if res.status_code == 200:
                models = res.json().get("data", [])
                excluded = ("whisper", "tts", "guard", "safeguard", "embed")
                chat_ids = [
                    m["id"] for m in models
                    if m.get("active", True)
                    and not any(tag in m["id"].lower() for tag in excluded)
                ]
                if chat_ids:
                    def _priority(model_id: str) -> tuple[int, str]:
                        m_low = model_id.lower()
                        if "gpt-oss-120b" in m_low:
                            return (0, model_id)
                        if "gpt-oss" in m_low:
                            return (1, model_id)
                        if "qwen" in m_low:
                            return (2, model_id)
                        return (3, model_id)

                    return sorted(chat_ids, key=_priority)
        except Exception:
            pass
        return fallback
