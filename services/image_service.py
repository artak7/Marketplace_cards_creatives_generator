import os
import platform
from PIL import Image, ImageDraw, ImageFont, ImageOps
from services.shape_strategies import PrintShapeFactory
from i18n.translator import Translator

class ImageService:
    """Комбинирует мокапы, принты и динамическую инфографику."""

    @staticmethod
    def create_mockup(
        base_tshirt_source,
        print_img: Image.Image,
        shape_id: str = "free",
        lang: str = "ru"
    ) -> Image.Image:
        try:
            with Image.open(base_tshirt_source) as img:
                tshirt = img.convert("RGBA")
        except Exception as e:
            raise FileNotFoundError(Translator.t("err_mockup_open", lang=lang, err=e))
        
        target_size = tshirt.size
        bg = Image.new("RGBA", target_size, "#2c3e50")

        # Применяем выбранную стратегию формы (вырезка контура, арка, круг, щит и т.д.)
        shape_strategy = PrintShapeFactory.get_strategy(shape_id)
        shaped_print = shape_strategy.apply(print_img)

        # Пропорциональное масштабирование без искажения сторон
        max_print_box = (int(target_size[0] * 0.36), int(target_size[1] * 0.42))
        print_resized = ImageOps.contain(shaped_print, max_print_box, Image.Resampling.LANCZOS)

        # Лёгкая прозрачность для имитации текстуры ткани
        alpha = print_resized.getchannel("A").point(lambda x: int(x * 0.92))
        print_resized.putalpha(alpha)

        print_layer = Image.new("RGBA", target_size, (0, 0, 0, 0))
        x_pos = (target_size[0] - print_resized.width) // 2
        y_pos = int(target_size[1] * 0.24)
        print_layer.paste(print_resized, (x_pos, y_pos))

        composed = Image.alpha_composite(bg, tshirt)
        final_mockup = Image.alpha_composite(composed, print_layer)

        for obj in (tshirt, bg, shaped_print, print_resized, composed, print_layer):
            obj.close()

        return final_mockup

    @staticmethod
    def apply_infographics(image: Image.Image, badges: list) -> Image.Image:
        composed_image = image.copy()
        draw = ImageDraw.Draw(composed_image)
        width, height = composed_image.size

        font_size = int(width * 0.038)
        font = ImageService._load_system_font(font_size)

        padding_x = int(width * 0.05)
        badge_h = int(height * 0.068)
        side_padding = int(width * 0.05)
        max_badge_width = width - (padding_x * 2)
        current_y = padding_x

        for badge in badges:
            if not badge.get("enabled") or not badge.get("text", "").strip():
                continue

            text = badge["text"].strip().upper()
            color = badge["color"]

            # Обрезаем текст, если плашка выходит за правую границу холста
            while text:
                text_width = int(font.getlength(text))
                if text_width + side_padding <= max_badge_width:
                    break
                text = text[:-1]

            calculated_width = text_width + side_padding
            draw.rounded_rectangle(
                [padding_x, current_y, padding_x + calculated_width, current_y + badge_h],
                radius=int(badge_h * 0.25),
                fill=color
            )

            text_x = padding_x + (side_padding // 2)
            text_y = current_y + int(badge_h * 0.20)
            draw.text((text_x, text_y), text, fill="white", font=font)
            current_y += badge_h + int(height * 0.02)

        return composed_image

    @staticmethod
    def _load_system_font(font_size: int) -> ImageFont.FreeTypeFont:
        local_font_path = os.path.join("assets", "Montserrat-Bold.ttf")
        if os.path.exists(local_font_path):
            try:
                return ImageFont.truetype(local_font_path, font_size)
            except Exception:
                pass

        system = platform.system()
        candidates = []
        if system == "Windows":
            candidates = ["arialbd.ttf", "arial.ttf"]
        elif system == "Darwin":
            candidates = ["/Library/Fonts/Arial Bold.ttf", "/Library/Fonts/Arial.ttf"]
        else:
            candidates = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
            ]

        for path in candidates:
            try:
                return ImageFont.truetype(path, font_size)
            except Exception:
                continue

        return ImageFont.load_default()