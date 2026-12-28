# 🎨 WB Fashion Card Generator (Multi-AI + Pillow + S3 + WB API)

[![Русский](https://img.shields.io/badge/Language-English-blue.svg)](README.MD)
[![English](https://img.shields.io/badge/Язык-Русский-lightgrey.svg)](README_EN.MD)

🌐 **Language:** [Русский](README.MD) | **English**

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.30+-FF4B4B.svg)
![Pillow](https://img.shields.io/badge/Pillow-10.1+-green.svg)
![License](https://img.shields.io/badge/license-MIT-black.svg)

A multi-provider AI assistant for e-commerce sellers (Wildberries, Amazon, Etsy, Shopify). The app brainstorms commercial t-shirt print concepts, writes SEO titles and descriptions, generates print artwork via your chosen image model, removes backgrounds or applies die-cut geometric masks, composites realistic apparel mockups with dynamic infographic badges, and exports finished product cards directly to the Wildberries Seller Portal via the official API v2/v3.

---

## ✨ Key Features

*   **🌐 Full Bilingual Support (`🇷🇺 RU / 🇬🇧 EN`):** Switch the UI and prompt generation language in one click directly in the sidebar. In Russian mode, the LLM writes SEO copy tailored for **Wildberries**; in English mode, it generates high-converting listings for **Amazon / Etsy / Shopify**. Selected providers, models, and API keys persist across language switches.
*   **🧠 Multi-Provider SEO Generator (Groq by Default):** Switch text providers and models on the fly without editing code — **GroqCloud** (with automatic model discovery and priority sorting for `gpt-oss-120b` and `qwen`), **OpenRouter** (with automatic fetching of free `:free` models), **RouterAI**, **LLM Router**, **Google Gemini**, or any OpenAI-compatible endpoint.
*   **🎯 25+ Commercial Themes & 12 Art Styles:** Built-in art direction covering nature and travel, world capitals and landmarks, football and sports culture, classical sculpture, portraits, pop-art, vintage travel posters, and bold typography with automatic coordinates and slogans.
*   **📐 Print Shape Selector & Smart Background Removal:** 6 composition modes (**No Frame / Free Die-Cut Silhouette with automatic flood-fill background removal**, **Arch**, **Circle / Emblem Badge**, **Shield / Sports Crest**, **Vertical Editorial Poster 3:4**, and **Rounded Square**). Change the crop shape of an already generated print without re-calling the image AI.
*   **🎨 Flexible Print Image Generation (Cloudflare by Default):** Choose your image backend in the UI — **Cloudflare Workers AI** (free daily Flux tier), **Hugging Face**, **Pollinations.ai** (free without an API key), or **Fal.ai** (Ideogram / Recraft).
*   **👕 Mockup Library & Instant Refresh:** Pick a base t-shirt from built-in presets or upload your own PNG/JPG template with proportional print placement and subtle fabric texture blending.
*   **☁️ Secure S3 Cloud Storage:** Upload finished cards to a private S3-compatible bucket (Yandex Cloud, VK Cloud, AWS, Backblaze B2) using temporary **Presigned URLs** (7-day expiration) instead of public bucket permissions.
*   **📤 Streamlined Wildberries Export (API v2/v3):** Automatic unique SKU (`Vendor Code`) and EAN-13 barcode generation for every new card, nomenclature (`nmID`) polling, media attachment, and a built-in WB validation error log viewer.

---

## 🏗️ Project Architecture (SOLID / Strategy / Factory)

The codebase is separated into independent UI, localization, configuration, and external service layers:

*   `app.py` — Thin Streamlit entry point, resource caching, and session state initialization.
*   `config.py` — Environment variable management, language-agnostic AI provider registries, and live model fetching for Groq and OpenRouter.
*   `i18n/` — Localization layer:
    *   `translator.py` — Centralized translation service for UI labels, prompts, shapes, colors, and exceptions (`RU / EN`).
*   `components/` — Modular UI steps:
    *   `sidebar_settings.py` — Language switcher, AI provider/model selectors, and API key inputs.
    *   `seo_step.py` — Print shape selector, concept generation, and manual editing of title, SEO description, and prompt.
    *   `infographic_step.py` — Base mockup selection, infographic badge styling, and product specifications.
    *   `render_step.py` — Print generation, mockup compositing, and instant shape/badge re-rendering without spending AI credits.
    *   `wb_export_step.py` — S3 upload, WB card creation, `nmID` status polling, automatic SKU reset for batch workflows, and API error log viewer.
*   `services/` — Business logic and external API integrations:
    *   `ai_service.py` — Universal adapter for OpenAI-compatible LLMs (with provider-specific reasoning parameters) and image generation APIs.
    *   `shape_strategies.py` — **Strategy** and **Factory** patterns for flood-fill background removal with edge smoothing and supersampled geometric masks.
    *   `image_service.py` — Layer compositing, cross-platform font loading from `assets/`, and Pillow infographic rendering.
    *   `s3_service.py` — S3-compatible storage integration and Presigned URL generation.
    *   `wb_service.py` — Wildberries Content API v2/v3 client with browser TLS fingerprint emulation (`curl_cffi`).

---

## 🚀 Quick Start

### 📋 Prerequisites
*   **Python 3.10+** installed
*   Base t-shirt mockup templates (`tshirt_base_grey.png`, `tshirt_base.png`, `tshirt_base_2.png`) in the project root directory.

### 1. Clone and Install Dependencies
```bash
git clone https://github.com/artak7/Marketplace_cards_creatives_generator
```

Create a virtual environment and install the required packages:
```bash
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env_example` to `.env` and fill in your API keys (any key can also be entered or overridden directly in the app sidebar):

```ini
# Text Providers (Groq is selected by default)
GROQ_API_KEY=gsk_your_groq_api_key_here
OPENROUTER_API_KEY=sk-or-v1-your_key_here
ROUTERAI_API_KEY=
LLM_ROUTER_API_KEY=
GEMINI_API_KEY=

# Image Providers (Cloudflare is selected by default; Pollinations.ai works without a key)
CF_ACCOUNT_ID=your_cloudflare_account_id
CF_API_TOKEN=your_cloudflare_api_token
HF_TOKEN=
FAL_KEY=

# Optional: Wildberries API Token with "Content" permissions
WB_API_TOKEN=

# S3 Storage Settings (AWS, Backblaze B2, Yandex Cloud, VK Cloud)
S3_ACCESS_KEY_ID=your_access_key
S3_SECRET_ACCESS_KEY=your_secret_key
S3_ENDPOINT_URL=https://amazonaws.com
S3_BUCKET_NAME=your_bucket_name
S3_REGION=us-east-1
```

### 3. Run the Application
```bash
streamlit run app.py
```
The web interface will open in your browser at `http://localhost:8501`.

---

## 🛠️ How to Use

1.  **Language & AI Providers (Left Sidebar):** Switch between `🇷🇺 Русский` and `🇬🇧 English`, and select your preferred text provider (**Groq**, **OpenRouter**, etc.) and image provider (**Cloudflare Workers AI**, **Pollinations.ai**, etc.).
2.  **Print Shape, Concept & SEO Copy:** Choose a print shape (**No Frame**, **Arch**, **Circle**, **Shield**, etc.) and click **🤖 Generate Idea & SEO Copy**. The AI will generate a title, SEO description, and an image prompt tailored to your selected geometry.
3.  **Mockup, Badges & Product Specs:** Expand **🎨 Mockup, Badges & Product Specs** to select a t-shirt template (or upload your own), customize badge text and colors, and enter product specifications.
4.  **Rendering & Quick Tweaks:** Click **🚀 Generate Print & Card**. To change only the print cutout shape, badge colors, or mockup template without regenerating the artwork, click **🏷 Refresh Mockup & Badges Only**. You can download the finished JPEG anytime via **📥 Download Final Card (JPG)**.
5.  **Export to Wildberries (2-Step Workflow):**
    *   Enter your WB API token ("Content" scope), verify the auto-generated SKU and EAN-13 barcode, and click **📤 Step 1: Create Card on WB**.
    *   Wait 15–30 seconds and click **🔄 Check Status & Attach Photo** — the app will fetch the assigned `nmID`, attach the product image, and automatically generate a fresh SKU for your next card.

> ⚠️ **Note on VPN Usage:** If you use a VPN to access international AI APIs, **disable it before exporting cards to Wildberries** — WB's anti-bot firewall (WBAAS) blocks API requests originating from foreign or datacenter IP addresses (HTTP error `498`).

---

## 🛡️ Security

*   **Credential Isolation:** All sensitive credentials (AI keys, S3 secrets, WB tokens) are stored in `.env` and excluded from version control via `.gitignore`.
*   **Private Cloud Bucket:** Images uploaded to S3 never use `public-read` ACLs — temporary **Presigned URLs** are generated solely for Wildberries media ingestion.
*   **Direct Token Transmission:** Seller API tokens are never written to disk and are transmitted directly to Wildberries over HTTPS.

---

## 📝 License

This project is licensed under the MIT License. You are free to use, modify, and distribute it for both personal and commercial purposes.
