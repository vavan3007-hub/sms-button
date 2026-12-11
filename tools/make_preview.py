"""Рендер макета интерфейса в docs/preview.png (без Android SDK).

Запуск:
    python tools/make_preview.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "preview.png"

S = 2  # суперсэмплинг
W, H = 1320, 1000
SW, SH = 340, 720

BRAND = (15, 123, 79)
BRAND_SOFT = (227, 245, 236)
INK = (20, 25, 21)
MUTED = (107, 114, 128)
LINE = (227, 231, 235)
BG = (241, 244, 240)
FIELD_BORDER = (200, 207, 201)
MSG_BG = (238, 242, 246)
WHITE = (255, 255, 255)

FONT_DIR = Path("C:/Windows/Fonts")
REG = str(FONT_DIR / "segoeui.ttf")
BOLD = str(FONT_DIR / "segoeuib.ttf")
LIGHT = str(FONT_DIR / "segoeuil.ttf")

_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(path: str, size: float) -> ImageFont.FreeTypeFont:
    key = (path, int(size * 10))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, int(round(size * S)))
    return _font_cache[key]


class Canvas:
    def __init__(self, image: Image.Image) -> None:
        self.image = image
        self.draw = ImageDraw.Draw(image)

    def rect(self, x, y, w, h, fill, radius=0, outline=None, width=1) -> None:
        box = [x * S, y * S, (x + w) * S - 1, (y + h) * S - 1]
        if radius:
            self.draw.rounded_rectangle(box, radius=radius * S, fill=fill, outline=outline, width=int(width * S))
        else:
            self.draw.rectangle(box, fill=fill, outline=outline, width=int(width * S))

    def text(self, x, y, value, f, fill, anchor="la") -> None:
        self.draw.text((x * S, y * S), value, font=f, fill=fill, anchor=anchor)

    def width(self, value, f) -> float:
        return self.draw.textlength(value, font=f) / S

    def wrap(self, value, f, max_w) -> list[str]:
        lines: list[str] = []
        current = ""
        for word in value.split():
            candidate = f"{current} {word}".strip()
            if self.width(candidate, f) <= max_w or not current:
                current = candidate
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def paragraph(self, x, y, value, f, fill, max_w, line_h, max_lines=None) -> float:
        lines = self.wrap(value, f, max_w)
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
        for line in lines:
            self.text(x, y, line, f, fill)
            y += line_h
        return y

    def dim(self, alpha: int = 150) -> None:
        overlay = Image.new("RGBA", self.image.size, (6, 12, 9, alpha))
        self.image.alpha_composite(overlay)


def bubble(c: Canvas, cx, cy, size, color) -> None:
    w = size
    h = size * 0.72
    x = cx - w / 2
    y = cy - h / 2 - size * 0.06
    c.rect(x, y, w, h, color, radius=size * 0.2)
    c.draw.polygon(
        [
            ((x + w * 0.22) * S, (y + h - 1) * S),
            ((x + w * 0.22) * S, (y + h + size * 0.26) * S),
            ((x + w * 0.46) * S, (y + h - 1) * S),
        ],
        fill=color,
    )


def status_bar(c: Canvas, dark: bool) -> None:
    color = (17, 17, 17) if dark else (255, 255, 255)
    c.text(16, 6, "9:41", font(BOLD, 10), color)
    for i in range(2):
        c.rect(278 + i * 14, 9, 12, 6, color, radius=1)
    c.rect(306, 8, 14, 8, None, radius=2, outline=color, width=1)
    c.rect(307.5, 9.5, 9, 5, color, radius=1)
    c.rect(321, 10.5, 2, 3, color, radius=1)


def gradient(w: int, h: int) -> Image.Image:
    top, mid, bottom = (15, 61, 36), (16, 109, 70), (10, 46, 30)
    img = Image.new("RGB", (1, h))
    px = img.load()
    for i in range(h):
        t = i / (h - 1)
        if t < 0.55:
            k, a, b = t / 0.55, top, mid
        else:
            k, a, b = (t - 0.55) / 0.45, mid, bottom
        px[0, i] = tuple(int(a[j] + (b[j] - a[j]) * k) for j in range(3))
    return img.resize((w, h))


def settings_screen(c: Canvas) -> None:
    c.rect(0, 0, SW, SH, BG)
    status_bar(c, dark=True)
    top = 26

    c.rect(16, top + 14, 44, 44, BRAND, radius=13)
    bubble(c, 38, top + 36, 22, WHITE)
    c.text(72, top + 13, "SMS-кнопка", font(BOLD, 19), INK)
    c.text(72, top + 39, "Одно нажатие — одно подтверждённое SMS", font(REG, 8.5), MUTED)

    # Получатель
    cy = top + 70
    c.rect(16, cy, 308, 154, WHITE, radius=18, outline=LINE, width=1)
    c.text(28, cy + 12, "Получатель", font(BOLD, 13), INK)
    for index, (label, value) in enumerate(
        (("Имя клиента", "Иван Петров"), ("Номер телефона", "+7 999 123-45-67"))
    ):
        fy = cy + 34 + index * 56
        c.rect(28, fy, 284, 38, WHITE, radius=10, outline=FIELD_BORDER, width=1)
        c.text(36, fy + 5, label, font(REG, 7.5), MUTED)
        c.text(36, fy + 16, value, font(REG, 11), INK)
    c.text(28, cy + 76, "Показывается в окне подтверждения", font(REG, 7.5), MUTED)
    c.text(28, cy + 132, "Можно с пробелами и дефисами — сохранится как +7…", font(REG, 7.5), MUTED)

    # Текст сообщения
    cy = top + 236
    c.rect(16, cy, 308, 118, WHITE, radius=18, outline=LINE, width=1)
    c.text(28, cy + 12, "Текст сообщения", font(BOLD, 13), INK)
    c.rect(28, cy + 32, 284, 58, WHITE, radius=10, outline=FIELD_BORDER, width=1)
    c.paragraph(
        36, cy + 39,
        "Здравствуйте! Ваш заказ №1234 готов к выдаче. Заберите его сегодня до 20:00.",
        font(REG, 9.5), INK, 268, 12, max_lines=3,
    )
    c.text(312, cy + 95, "Символов: 76 · SMS: 2", font(REG, 8.5), MUTED, anchor="ra")

    # Кнопки
    c.rect(16, top + 366, 308, 44, BRAND, radius=13)
    c.text(170, top + 378, "Сохранить", font(BOLD, 11.5), WHITE, anchor="ma")
    c.rect(16, top + 420, 308, 44, None, radius=13, outline=(185, 201, 192), width=1)
    c.text(170, top + 432, "Проверить отправку", font(BOLD, 11.5), BRAND, anchor="ma")

    # Разрешение
    cy = top + 478
    c.rect(16, cy, 308, 86, WHITE, radius=18, outline=LINE, width=1)
    c.text(28, cy + 12, "Разрешение на SMS", font(BOLD, 13), INK)
    c.paragraph(
        28, cy + 34,
        "Разрешено. Приложение может отправлять SMS после подтверждения.",
        font(REG, 8.5), MUTED, 284, 11, max_lines=2,
    )
    c.rect(28, cy + 60, 62, 18, BRAND_SOFT, radius=9)
    c.text(59, cy + 64, "Разрешено", font(BOLD, 8), (10, 92, 59), anchor="ma")

    # Виджет (карточка уходит за нижний край — экран прокручивается)
    cy = top + 576
    c.rect(16, cy, 308, 150, WHITE, radius=18, outline=LINE, width=1)
    c.text(28, cy + 12, "Виджет-иконка на главном экране", font(BOLD, 13), INK)
    c.paragraph(
        28, cy + 34,
        "Кнопка размером с иконку встаёт в общий ряд приложений. Нажатие открывает окно подтверждения.",
        font(REG, 8.5), MUTED, 284, 11, max_lines=3,
    )
    c.rect(28, cy + 74, 120, 34, None, radius=11, outline=(185, 201, 192), width=1)
    c.text(88, cy + 83, "Добавить виджет", font(BOLD, 9), BRAND, anchor="ma")

    c.rect(110, 706, 120, 4, (203, 209, 204), radius=2)


ICON_COLORS = [
    (91, 124, 156), (176, 124, 96), (122, 140, 110), (140, 120, 160),
    (78, 140, 134), (124, 135, 148), (176, 138, 78), (168, 112, 122),
    (96, 128, 108), (150, 130, 150), (110, 140, 170), (180, 150, 110),
]


def app_tile(c: Canvas, x: float, y: float, size: float, color, variant: int) -> None:
    c.rect(x, y, size, size, color, radius=size * 0.29)
    light = tuple(min(255, int(ch * 0.7 + 85)) for ch in color)
    cx, cy = x + size * 0.5, y + size * 0.5
    if variant % 3 == 0:
        c.draw.ellipse(
            [(cx - size * 0.17) * S, (cy - size * 0.17) * S,
             (cx + size * 0.17) * S, (cy + size * 0.17) * S],
            fill=light,
        )
    elif variant % 3 == 1:
        c.rect(cx - size * 0.18, cy - size * 0.18, size * 0.36, size * 0.36, light, radius=size * 0.1)
    else:
        for i in range(3):
            c.rect(cx - size * 0.2, cy - size * 0.14 + i * size * 0.12, size * 0.4, size * 0.06, light, radius=2)


def sms_tile(c: Canvas, x: float, y: float, size: float = 56) -> None:
    c.rect(x, y, size, size, BRAND, radius=size * 0.30)
    bubble(c, x + size * 0.5, y + size * 0.40, size * 0.46, WHITE)
    c.text(x + size * 0.5, y + size * 0.66, "SMS", font(BOLD, 7), WHITE, anchor="ma")


def home_screen(c: Canvas, with_clock: bool = True) -> None:
    c.image.paste(gradient(SW * S, SH * S), (0, 0))
    status_bar(c, dark=False)
    if with_clock:
        c.text(170, 54, "9:41", font(LIGHT, 52), WHITE, anchor="ma")
        c.text(170, 112, "четверг, 11 декабря", font(REG, 9.5), (255, 255, 255), anchor="ma")

    cols = 4
    step = 68
    left = (SW - (cols - 1) * step - 56) / 2
    top = 186
    for row in range(3):
        for col in range(cols):
            index = row * cols + col
            x = left + col * step
            y = top + row * 74
            if index == 2:
                sms_tile(c, x, y)
            else:
                app_tile(c, x, y, 56, ICON_COLORS[index % len(ICON_COLORS)], index)

    for col in range(4):
        app_tile(
            c,
            left + col * step,
            612,
            56,
            ICON_COLORS[(col + 5) % len(ICON_COLORS)],
            col + 7,
        )

    c.rect(110, 706, 120, 4, (235, 242, 237), radius=2)


def confirm_screen(c: Canvas) -> None:
    home_screen(c)
    c.dim(150)

    dx, dy, dw, dh = 20, 214, 300, 292
    c.rect(dx, dy, dw, dh, WHITE, radius=22)
    inner = dx + 16
    bubble(c, inner + 9, dy + 22, 15, BRAND)
    c.text(inner + 22, dy + 13, "Отправить SMS?", font(BOLD, 16), INK)
    c.text(inner + 22, dy + 34, "Проверьте получателя и текст", font(REG, 8.5), MUTED)
    c.rect(inner, dy + 50, dw - 32, 1, LINE)

    c.text(inner, dy + 58, "КЛИЕНТ", font(BOLD, 7), MUTED)
    c.text(inner, dy + 68, "Иван Петров", font(BOLD, 13), INK)
    c.text(inner, dy + 90, "НОМЕР", font(BOLD, 7), MUTED)
    c.text(inner, dy + 100, "+7 999 123-45-67", font(REG, 11), INK)
    c.text(inner, dy + 122, "ТЕКСТ", font(BOLD, 7), MUTED)

    c.rect(inner, dy + 134, dw - 32, 60, MSG_BG, radius=11)
    c.paragraph(
        inner + 9, dy + 141,
        "Здравствуйте! Ваш заказ №1234 готов к выдаче. Заберите его сегодня до 20:00.",
        font(REG, 9), INK, dw - 50, 11.5, max_lines=4,
    )
    c.text(inner, dy + 200, "2 SMS · 76 симв.", font(REG, 7.5), MUTED)
    c.paragraph(
        inner, dy + 212,
        "SMS уйдёт сразу после нажатия «Отправить». Отправка может быть платной.",
        font(REG, 7.5), MUTED, dw - 32, 10, max_lines=2,
    )

    send_w = 92
    send_x = dx + dw - 16 - send_w
    c.rect(send_x, dy + 242, send_w, 30, BRAND, radius=10)
    c.text(send_x + send_w / 2, dy + 250, "Отправить", font(BOLD, 9.5), WHITE, anchor="ma")
    c.text(send_x - 12, dy + 250, "Отмена", font(BOLD, 9.5), BRAND, anchor="ra")


def render(draw_fn) -> Image.Image:
    img = Image.new("RGBA", (SW * S, SH * S), (0, 0, 0, 0))
    draw_fn(Canvas(img))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, img.size[0] - 1, img.size[1] - 1], radius=36 * S, fill=255
    )
    img.putalpha(mask)
    return img


def phone(c: Canvas, x: float, y: float) -> tuple[float, float]:
    c.rect(x, y, 360, 740, (13, 18, 16), radius=44)
    c.rect(x + 10, y + 10, SW, SH, WHITE, radius=36)
    return x + 10, y + 10


def main() -> None:
    image = Image.new("RGBA", (W * S, H * S), BG + (255,))
    c = Canvas(image)

    c.text(55, 44, "SMS-кнопка", font(BOLD, 30), INK)
    c.text(55, 82, "Макет интерфейса: настройки, виджет на главном экране, подтверждение отправки",
           font(REG, 12.5), MUTED)

    for x, render_fn in (
        (55, settings_screen),
        (480, home_screen),
        (905, confirm_screen),
    ):
        px, py = phone(c, x, 125)
        screen = render(render_fn)
        image.paste(screen, (int(px * S), int(py * S)), screen)

    c.text(235, 885, "Настройки: клиент, номер, текст", font(REG, 10.5), MUTED, anchor="ma")
    c.text(660, 885, "Виджет размером с иконку — в общей сетке", font(REG, 10.5), MUTED, anchor="ma")
    c.text(1085, 885, "Подтверждение: кому и что уйдёт", font(REG, 10.5), MUTED, anchor="ma")

    c.text(55, 930, "SMS уходит только после «Отправить». Без разрешения SEND_SMS приложение попросит его выдать.",
           font(REG, 11), MUTED)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").resize((W, H), Image.LANCZOS).save(OUT)
    print(f"Сохранено: {OUT}")


if __name__ == "__main__":
    main()
