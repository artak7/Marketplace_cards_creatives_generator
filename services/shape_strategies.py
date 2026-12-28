from abc import ABC, abstractmethod
from PIL import Image, ImageDraw, ImageFilter, ImageChops

class PrintShapeStrategy(ABC):
    """Абстрактная стратегия трансформации формы принта (Open/Closed Principle)."""

    @abstractmethod
    def apply(self, image: Image.Image) -> Image.Image:
        """Возвращает копию изображения с применённой маской/вырезкой."""
        pass

    @staticmethod
    def _create_smooth_mask(size: tuple[int, int], draw_callback) -> Image.Image:
        """Создаёт антиалиасинговую маску через суперсэмплинг (x2) для идеальных краёв без лесенок."""
        scale = 2
        hi_res = (size[0] * scale, size[1] * scale)
        mask = Image.new("L", hi_res, 0)
        draw = ImageDraw.Draw(mask)
        draw_callback(draw, hi_res)
        return mask.resize(size, Image.Resampling.LANCZOS)


class FreeSilhouetteStrategy(PrintShapeStrategy):
    """Удаляет однотонный квадратный фон по краям, оставляя свободный контур рисунка."""

    def __init__(self, tolerance: int = 42):
        self.tolerance = tolerance

    def apply(self, image: Image.Image) -> Image.Image:
        rgba = image.convert("RGBA")
        rgb = rgba.convert("RGB")
        w, h = rgb.size

        # Берём образцы цвета фона по 4 углам (с небольшим отступом от края)
        margin = max(2, min(w, h) // 50)
        corners = [
            (margin, margin),
            (w - margin - 1, margin),
            (margin, h - margin - 1),
            (w - margin - 1, h - margin - 1),
        ]

        marker_color = (255, 0, 254)
        work_rgb = rgb.copy()
        for pt in corners:
            if work_rgb.getpixel(pt) != marker_color:
                ImageDraw.floodfill(work_rgb, pt, marker_color, thresh=self.tolerance)

        # Формируем альфа-маску: всё, что залито marker_color, становится прозрачным
        mask_data = [
            0 if px == marker_color else 255
            for px in work_rgb.getdata()
        ]
        bg_mask = Image.new("L", (w, h))
        bg_mask.putdata(mask_data)

        # Убираем одиночный шум и слегка смягчаем контур вырезки
        bg_mask = bg_mask.filter(ImageFilter.MinFilter(3))
        bg_mask = bg_mask.filter(ImageFilter.GaussianBlur(radius=1.0))

        existing_alpha = rgba.getchannel("A")
        final_alpha = ImageChops.multiply(existing_alpha, bg_mask)
        rgba.putalpha(final_alpha)

        # Обрезаем лишние прозрачные поля вокруг рисунка, чтобы принт масштабировался крупно
        bbox = rgba.getbbox()
        return rgba.crop(bbox) if bbox else rgba


class CircleBadgeStrategy(PrintShapeStrategy):
    """Круглая эмблема / значок."""

    def apply(self, image: Image.Image) -> Image.Image:
        rgba = image.convert("RGBA")
        w, h = rgba.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        cropped = rgba.crop((left, top, left + side, top + side))

        mask = self._create_smooth_mask(
            cropped.size,
            lambda draw, sz: draw.ellipse([4, 4, sz[0] - 4, sz[1] - 4], fill=255)
        )
        cropped.putalpha(ImageChops.multiply(cropped.getchannel("A"), mask))
        return cropped


class ArchPosterStrategy(PrintShapeStrategy):
    """Винтажная арка (идеально для городов, природы и чудес света)."""

    def apply(self, image: Image.Image) -> Image.Image:
        rgba = image.convert("RGBA")
        w, h = rgba.size

        def _draw_arch(draw: ImageDraw.ImageDraw, sz: tuple[int, int]):
            sw, sh = sz
            pad = 6
            # Верхняя полуокружность + прямоугольное основание
            draw.ellipse([pad, pad, sw - pad, sw - pad], fill=255)
            draw.rectangle([pad, sw // 2, sw - pad, sh - pad], fill=255)

        mask = self._create_smooth_mask((w, h), _draw_arch)
        rgba.putalpha(ImageChops.multiply(rgba.getchannel("A"), mask))
        return rgba


class ShieldCrestStrategy(PrintShapeStrategy):
    """Спортивный / футбольный герб-щит."""

    def apply(self, image: Image.Image) -> Image.Image:
        rgba = image.convert("RGBA")
        w, h = rgba.size

        def _draw_shield(draw: ImageDraw.ImageDraw, sz: tuple[int, int]):
            sw, sh = sz
            mx = int(sw * 0.08)
            my = int(sh * 0.04)
            points = [
                (mx, my),
                (sw - mx, my),
                (sw - mx, int(sh * 0.56)),
                (sw // 2, sh - my),
                (mx, int(sh * 0.56)),
            ]
            draw.polygon(points, fill=255)

        mask = self._create_smooth_mask((w, h), _draw_shield)
        rgba.putalpha(ImageChops.multiply(rgba.getchannel("A"), mask))
        bbox = rgba.getbbox()
        return rgba.crop(bbox) if bbox else rgba


class VerticalPosterStrategy(PrintShapeStrategy):
    """Вертикальный постер 3:4 со скруглёнными углами."""

    def apply(self, image: Image.Image) -> Image.Image:
        rgba = image.convert("RGBA")
        w, h = rgba.size
        target_w = int(h * 0.76)
        left = max(0, (w - target_w) // 2)
        cropped = rgba.crop((left, 0, left + target_w, h))

        mask = self._create_smooth_mask(
            cropped.size,
            lambda draw, sz: draw.rounded_rectangle(
                [4, 4, sz[0] - 4, sz[1] - 4],
                radius=int(sz[0] * 0.08),
                fill=255
            )
        )
        cropped.putalpha(ImageChops.multiply(cropped.getchannel("A"), mask))
        return cropped


class RoundedSquareStrategy(PrintShapeStrategy):
    """Классический квадрат с мягким скруглением углов."""

    def apply(self, image: Image.Image) -> Image.Image:
        rgba = image.convert("RGBA")
        mask = self._create_smooth_mask(
            rgba.size,
            lambda draw, sz: draw.rounded_rectangle(
                [4, 4, sz[0] - 4, sz[1] - 4],
                radius=int(sz[0] * 0.07),
                fill=255
            )
        )
        rgba.putalpha(ImageChops.multiply(rgba.getchannel("A"), mask))
        return rgba


class PrintShapeFactory:
    """Фабрика стратегий форм принтов."""

    _STRATEGIES: dict[str, PrintShapeStrategy] = {
        "free": FreeSilhouetteStrategy(),
        "arch": ArchPosterStrategy(),
        "circle": CircleBadgeStrategy(),
        "shield": ShieldCrestStrategy(),
        "poster": VerticalPosterStrategy(),
        "square": RoundedSquareStrategy(),
    }

    @classmethod
    def get_strategy(cls, shape_id: str) -> PrintShapeStrategy:
        return cls._STRATEGIES.get(shape_id, cls._STRATEGIES["free"])
