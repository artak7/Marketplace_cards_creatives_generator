import re
import json
import random
import base64
import urllib.parse
from io import BytesIO
import requests
from openai import OpenAI
from PIL import Image
from i18n.translator import Translator

class AIService:
    """Универсальный сервис для работы с текстовыми и графическими нейросетевыми провайдерами."""

    THEMES = [
        "величественные горы, хвойный лес и атмосфера кемпинга",
        "океанские волны, сёрфинг и закат на побережье",
        "дикая природа, волки, медведи и северное сияние",
        "тропические джунгли, ботаника и экзотические растения",
        "космос, планеты, астронавты и далёкие галактики",
        "винтажный туристический постер: мировые столицы (Токио, Париж, Рим, Нью-Йорк)",
        "чудеса света и древняя архитектура (Колизей, пирамиды, античные храмы)",
        "эстетика путешествий по России: Байкал, Алтай, горы Кавказа и архитектура",
        "ночной неоновый мегаполис, уличные вывески и атмосфера Азии",
        "уютные европейские улочки, архитектура и старые трамваи",
        "футбольная культура, ретро-эстетика стадионов и страсть к игре",
        "уличный баскетбол, кроссовки и атмосфера стритбола 90-х",
        "автоспорт, гоночные болиды, ретро-автомобили и скорость",
        "скейтбординг, сноуборд и экстремальные виды спорта",
        "бокс, боевые искусства, дисциплина и сила духа",
        "античные статуи и классическая скульптура в современном уличном стиле",
        "стильные портреты, силуэты людей в очках и мода 80-90-х",
        "музыкальная культура, виниловые пластинки, рок и хип-хоп вайб",
        "японская эстетика, самураи, карпы кои и иероглифы",
        "мифология, легенды и эпические сюжеты",
        "крупная дерзкая типографика с мотивирующей фразой на английском",
        "минималистичный текст со смыслом и лаконичным символом",
        "ироничный юмор, сарказм и жизненные цитаты",
        "уютный кофейный вайб, книги и эстетика медленной жизни",
        "киберпанк, ретро-футуризм 80-х и синтвейв"
    ]

    ART_STYLES = [
        "vector t-shirt graphic design, isolated on solid dark background, clean edges, no mockup",
        "vintage travel poster illustration, retro colors, bold typography, centered composition",
        "90s vintage sports merchandise graphic, distressed screenprint texture, bold athletic lettering",
        "modern streetwear illustration, vibrant colors, crisp details, isolated on solid background",
        "minimalist fine line art with bold accent typography, flat vector style",
        "bold typographic t-shirt design, custom statement lettering, graphic layout, clean background",
        "retro halftone pop-art illustration, high contrast shadows, vibrant accent colors",
        "japanese ukiyo-e woodblock print inspired modern graphic, crisp outlines, rich colors",
        "engraving and etching vintage illustration style, detailed shading, monochrome with one accent color",
        "vaporwave and synthwave 80s retro aesthetic, neon gradients, grid and sun motif",
        "geometric Bauhaus and Swiss design style, clean shapes, balanced typography",
        "street art graffiti and stencil style, dynamic splashes, high contrast graphic"
    ]

    SHAPE_HINTS = {
        "free": "die-cut isolated graphic silhouette floating on a pure solid flat single-color background, NO rectangular border, NO frame, NO box around the art",
        "arch": "composition framed inside a tall vertical arch window shape, centered on solid background",
        "circle": "circular emblem badge composition, all elements neatly arranged inside a circle, centered on solid background",
        "shield": "classic athletic crest shield emblem composition, symmetrical sports badge layout, centered on solid background",
        "poster": "vertical editorial poster layout with balanced margins, centered on solid background",
        "square": "full-bleed square graphic artwork composition, centered",
    }

    @staticmethod
    def _build_url(subdomain: str, domain: str, *segments: str) -> str:
        slash = chr(47)
        host = f"{subdomain}.{domain}" if subdomain else domain
        clean_parts = [str(s).strip(slash) for s in segments if str(s).strip(slash)]
        if clean_parts:
            return "https:" + slash + slash + host + slash + slash.join(clean_parts)
        return "https:" + slash + slash + host

    @staticmethod
    def generate_seo_content(
        base_url: str,
        api_key: str,
        model: str,
        provider_name: str = "LLM",
        shape_id: str = "free",
        lang: str = "ru"
    ) -> dict:
        if not api_key:
            raise ValueError(Translator.t("err_llm_no_key", lang=lang, prov=provider_name))
        if not base_url or not model:
            raise ValueError(Translator.t("err_llm_no_url_model", lang=lang))

        random_theme = random.choice(AIService.THEMES)
        random_style = random.choice(AIService.ART_STYLES)
        seed = random.randint(1000, 99999)
        shape_hint = AIService.SHAPE_HINTS.get(shape_id, AIService.SHAPE_HINTS["free"])

        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=25.0,
            default_headers={
                "HTTP-Referer": AIService._build_url("", "github.com", "wb-card-generator"),
                "X-Title": "WB Card Generator"
            }
        )

        if lang == "en":
            system_prompt = (
                "You are a senior streetwear art director and e-commerce SEO copywriter (Amazon, Etsy, Shopify). "
                "Create a unique, high-converting t-shirt print concept.\n"
                "Reply STRICTLY with valid JSON without markdown wrappers with the following keys:\n"
                "1. 'prompt': detailed English image generation prompt ONLY for the print artwork on a solid single-color background "
                "(must include: isolated graphic design on solid single-color background, clean edges, no t-shirt, no clothing, no mockup, "
                "and strictly follow the requested composition shape).\n"
                "Typography rules inside the print (put exact text in double quotes):\n"
                "- If the theme is cities, countries, nature, or landmarks — include location name, elevation, or coordinates (e.g. \"TOKYO 35.6762° N\").\n"
                "- If the theme is football or sports — include a vintage athletic slogan or year (e.g. \"EST. 1998\", \"BEAUTIFUL GAME\").\n"
                "- If the theme is people, art, or typography — include a bold 1-4 word English statement.\n"
                "2. 'title': high-converting SEO product title in English (strictly up to 70 characters, include keywords: Oversized Graphic T-Shirt + theme keyword).\n"
                "3. 'description': engaging e-commerce SEO description in English (up to 900 characters; naturally include: oversized fit, 100% heavyweight cotton, streetwear graphic tee, unisex gift idea, and describe the artwork)."
            )
        else:
            system_prompt = (
                "Ты — топовый арт-директор стритвир-бренда одежды и SEO-специалист Wildberries. "
                "Создай уникальную коммерческую идею для принта на футболке, которую захочется купить.\n"
                "Ответь СТРОГО валидным JSON без markdown-оберток со следующими ключами:\n"
                "1. 'prompt': детальный промпт на английском языке ТОЛЬКО для самой иллюстрации принта на однотонном фоне "
                "(обязательно укажи: isolated graphic design on solid single-color background, clean edges, no t-shirt, no clothing, no mockup, "
                "и строго соблюдай заданную форму композиции).\n"
                "Правила оформления текста внутри принта (указывай точную надпись в двойных кавычках):\n"
                "- Если тема про города, страны, природу или чудеса света — добавь название локации, высоту гор или географические координаты (например, \"TOKYO 35.6762° N\" или \"ALTAI MOUNTAINS\").\n"
                "- Если тема про футбол или спорт — добавь винтажный спортивный девиз, год или игровую эстетику (например, \"EST. 1998\", \"BEAUTIFUL GAME\", \"NO LIMITS\").\n"
                "- Если тема про людей, искусство или типографику — добавь короткую дерзкую или вдохновляющую фразу на английском (1-4 слова).\n"
                "2. 'title': продающее название футболки для WB на русском (строго до 60 символов, обязательно включи ключи «футболка оверсайз с принтом» + ключевое слово по теме принта).\n"
                "3. 'description': живое SEO-описание для WB на русском (до 900 символов; органично впиши ключи: оверсайз, 100% хлопок, стильный принт, плотная ткань, подарок, унисекс, а также опиши сам сюжет принта)."
            )

        user_msg = (
            f"Generate a fresh concept (seed: {seed}). "
            f"Theme: {random_theme}. "
            f"Visual style: {random_style}. "
            f"Mandatory composition shape: {shape_hint}."
        )

        try:
            request_kwargs = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_msg}
                ],
                "temperature": 0.95,
            }

            base_lower = base_url.lower()
            prov_lower = provider_name.lower()

            if "openrouter" in prov_lower or "openrouter.ai" in base_lower:
                request_kwargs["extra_body"] = {"reasoning": {"effort": "none"}}
            elif ("groq" in prov_lower or "groq.com" in base_lower) and "gpt-oss" in model.lower():
                request_kwargs["reasoning_effort"] = "low"

            completion = client.chat.completions.create(**request_kwargs)
            raw_content = (completion.choices[0].message.content or "").strip()
            raw_content = re.sub(r"<think>.*?</think>", "", raw_content, flags=re.DOTALL).strip()

            if raw_content.startswith("```"):
                raw_content = raw_content.strip("`").removeprefix("json").strip()
            start_idx = raw_content.find("{")
            end_idx = raw_content.rfind("}")
            if start_idx != -1 and end_idx != -1:
                raw_content = raw_content[start_idx:end_idx + 1]
            data = json.loads(raw_content)
            return {
                "prompt": data.get("prompt", ""),
                "title": data.get("title", "")[:70 if lang == "en" else 60],
                "description": data.get("description", "")
            }
        except json.JSONDecodeError:
            raise ValueError(Translator.t("err_llm_json", lang=lang))
        except Exception as e:
            raise RuntimeError(Translator.t("err_llm_api", lang=lang, prov=provider_name, err=e))

    @staticmethod
    def generate_print_image(
        provider_id: str,
        prompt: str,
        model: str,
        credentials: dict,
        lang: str = "ru"
    ) -> Image.Image:
        clean_prompt = " ".join(prompt.split())
        if provider_id == "pollinations":
            return AIService._gen_pollinations(clean_prompt, model, lang)
        elif provider_id == "huggingface":
            return AIService._gen_huggingface(clean_prompt, model, credentials, lang)
        elif provider_id == "cloudflare":
            return AIService._gen_cloudflare(clean_prompt, model, credentials, lang)
        elif provider_id == "fal":
            return AIService._gen_fal(clean_prompt, model, credentials, lang)
        else:
            raise ValueError(Translator.t("err_img_unknown_prov", lang=lang, prov=provider_id))

    @staticmethod
    def _gen_pollinations(prompt: str, model: str, lang: str = "ru") -> Image.Image:
        encoded = urllib.parse.quote(prompt[:1000])
        seed = random.randint(1, 999999)
        base = AIService._build_url("image", "pollinations.ai", "prompt", encoded)
        url = f"{base}?width=1024&height=1024&model={model}&seed={seed}&nologo=true"
        res = requests.get(url, timeout=60)
        res.raise_for_status()
        if not res.headers.get("Content-Type", "").startswith("image/"):
            raise RuntimeError(Translator.t("err_img_poll_not_img", lang=lang))
        return Image.open(BytesIO(res.content)).convert("RGBA")

    @staticmethod
    def _gen_huggingface(prompt: str, model: str, credentials: dict, lang: str = "ru") -> Image.Image:
        hf_token = credentials.get("hf_token")
        if not hf_token:
            raise ValueError(Translator.t("err_img_hf_no_key", lang=lang))
        from huggingface_hub import InferenceClient
        try:
            client = InferenceClient(provider="auto", api_key=hf_token)
            image = client.text_to_image(prompt, model=model, width=1024, height=1024)
            return image.convert("RGBA")
        except Exception as e:
            raise RuntimeError(Translator.t("err_img_hf_api", lang=lang, err=e))

    @staticmethod
    def _gen_cloudflare(prompt: str, model: str, credentials: dict, lang: str = "ru") -> Image.Image:
        acc_id = credentials.get("cf_account_id")
        token = credentials.get("cf_api_token")
        if not acc_id or not token:
            raise ValueError(Translator.t("err_img_cf_no_key", lang=lang))
        url = AIService._build_url("api", "cloudflare.com", "client", "v4", "accounts", acc_id, "ai", "run", model)
        headers = {"Authorization": f"Bearer {token}"}
        res = requests.post(url, headers=headers, json={"prompt": prompt, "steps": 6}, timeout=60)
        if res.status_code != 200:
            raise RuntimeError(Translator.t("err_img_cf_api", lang=lang, code=res.status_code, text=res.text))
        img_b64 = res.json().get("result", {}).get("image")
        if not img_b64:
            raise RuntimeError(Translator.t("err_img_cf_no_img", lang=lang))
        return Image.open(BytesIO(base64.b64decode(img_b64))).convert("RGBA")

    @staticmethod
    def _gen_fal(prompt: str, model: str, credentials: dict, lang: str = "ru") -> Image.Image:
        fal_key = credentials.get("fal_key")
        if not fal_key:
            raise ValueError(Translator.t("err_img_fal_no_key", lang=lang))
        url = AIService._build_url("", "fal.run", model)
        headers = {
            "Authorization": f"Key {fal_key}",
            "Content-Type": "application/json"
        }
        payload = {"prompt": prompt, "image_size": "square_hd"}
        res = requests.post(url, headers=headers, json=payload, timeout=90)
        if res.status_code != 200:
            raise RuntimeError(Translator.t("err_img_fal_api", lang=lang, code=res.status_code, text=res.text))
        images = res.json().get("images",)
        if not images:
            raise RuntimeError(Translator.t("err_img_fal_empty", lang=lang))
        img_res = requests.get(images["url"], timeout=30)
        img_res.raise_for_status()
        return Image.open(BytesIO(img_res.content)).convert("RGBA")