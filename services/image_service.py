import platform
from PIL import Image, ImageDraw, ImageFont
import os

class ImageService:
    """Combines backgrounds, templates, prints, and custom dynamic infobox badges."""
    
    @staticmethod
    def create_mockup(base_tshirt_source, print_img: Image.Image) -> Image.Image:
        """Pastes the print naturally over a local or user-uploaded t-shirt mockup.
        base_tshirt_source can be a string path (str) or a Streamlit UploadedFile object."""
        # ИСПРАВЛЕНО: Безопасное открытие любого источника через контекстный менеджер (with)
        try:
            with Image.open(base_tshirt_source) as img:
                tshirt = img.convert("RGBA")
        except Exception as e:
            raise FileNotFoundError(
                f"Не удалось открыть базовый мокап. Убедитесь, что файл существует или "
                f"загружен корректный формат изображения. Ошибка: {str(e)}"
            )
        
        target_size = tshirt.size
        
        # Create a stylish dark-gray background flat image
        bg = Image.new("RGBA", target_size, "#2c3e50")
        
        # Calculate compact print constraints (35% of t-shirt size)
        print_width = int(target_size[0] * 0.35)
        print_resized = print_img.resize((print_width, print_width), Image.Resampling.LANCZOS)
        
        # Add minor opacity to show underlying fabric texture
        print_resized.putalpha(print_resized.getchannel('A').point(lambda x: int(x * 0.90)))
        
        # Place centered upper-chest
        print_layer = Image.new("RGBA", target_size, (0, 0, 0, 0))
        x_pos = (target_size[0] - print_width) // 2
        y_pos = int(target_size[1] * 0.25)
        print_layer.paste(print_resized, (x_pos, y_pos))
        
        # Merge layers
        composed = Image.alpha_composite(bg, tshirt)
         # ИСПРАВЛЕНО: Закрываем промежуточные тяжелые объекты Pillow для предотвращения утечек RAM
        tshirt.close()
        bg.close()
        print_resized.close()

        # Возвращаем финальный результат
        final_mockup = Image.alpha_composite(composed, print_layer)
        composed.close()
        print_layer.close()
        
        return final_mockup


    @staticmethod
    def apply_infographics(image: Image.Image, badges: list) -> Image.Image:
        """Renders dynamic colored labels cleanly onto the image."""
        composed_image = image.copy()
        draw = ImageDraw.Draw(composed_image)
        width, height = composed_image.size

        font_size = int(width * 0.04)
        font = ImageService._load_system_font(font_size)

        padding_x = int(width * 0.05)
        badge_h = int(height * 0.07)
        current_y = padding_x

        for badge in badges:
            if not badge.get("enabled") or not badge.get("text", "").strip():
                continue
            
            text = badge["text"].upper()
            color = badge["color"]
            
            # Dynamic horizontal scale based on length of the label text
            # calculated_width = int(len(text) * (font_size * 0.6) + 50)

            try:
                text_width = int(font.getlength(text))
            except AttributeError:
                # Более старый способ замера текста через draw.textbbox
                _, _, text_width, _ = draw.textbbox((0, 0), text, font=font)
            
            # Добавляем щедрый отступ (padding) слева и справа (например, по 30 пикселей с каждого края)
            side_padding = 60 
            calculated_width = text_width + side_padding
            
            draw.rounded_rectangle(
                [padding_x, current_y, padding_x + calculated_width, current_y + badge_h],
                radius=15,
                fill=color
            )

            # Центрируем текст внутри плашки по горизонтали с учетом наших отступов
            text_x = padding_x + (side_padding // 2)
            text_y = current_y + int(badge_h * 0.18)

            draw.text(
                (text_x, text_y),
                text,
                fill="white",
                font=font
            )
            current_y += badge_h + int(height * 0.02)

        return composed_image

    @staticmethod
    def _load_system_font(font_size: int) -> ImageFont.FreeTypeFont:
        """Безопасно загружает локальный шрифт с поддержкой кириллицы."""
        # Путь к нашему красивому шрифту внутри проекта
        local_font_path = os.path.join("assets", "Montserrat-Bold.ttf")
        
        # 1. Пробуем загрузить наш красивый локальный шрифт
        if os.path.exists(local_font_path):
            try:
                return ImageFont.truetype(local_font_path, font_size)
            except Exception:
                pass
        
        # 2. Если локального файла нет, пробуем стандартные системные пути
        import platform
        system = platform.system()
        try:
            if system == "Windows":
                return ImageFont.truetype("arial.ttf", font_size)
            elif system == "Darwin":  # macOS
                return ImageFont.truetype("/Library/Fonts/Arial.ttf", font_size)
            else:  # Linux (Streamlit Cloud)
                # Пытаемся найти стандартный Linux-шрифт с поддержкой кириллицы
                linux_fonts = [
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
                ]
                for path in linux_fonts:
                    if os.path.exists(path):
                        return ImageFont.truetype(path, font_size)
        except Exception:
            pass

        # 3. Крайний случай (может не поддерживать кириллицу, но спасёт от падения)
        return ImageFont.load_default()