from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os


def highlight_zones(image_path):

    img = Image.open(image_path).convert('RGBA')
    width, height = img.size
    pixels = np.array(img)

    hud_height = height // 5
    hud_top_y = height - hud_height

    # Определение цвета потолка
    center_x = width // 2
    ceiling_color = pixels[0, center_x]

    # Определение цвета пола
    offset = 100
    floor_color = pixels[hud_top_y - 5, center_x - offset]

    print('Цвета границ объектов:')
    print(f'Потолок -> {tuple(ceiling_color[:3])}')
    print(f'Пол -> {tuple(floor_color[:3])}')
    print(f'HUD -> от {hud_top_y} до {height-1}')

    # Пороги
    FLOOR_THRESHOLD = 30
    CEILING_THRESHOLD = 25

    # Создаем оверлей
    overlay = np.zeros((height, width, 4), dtype=np.uint8)

    # Проходим по всем пикселям
    for y in range(height):
        for x in range(width):
            pixel = pixels[y, x]

            # HUD
            if y >= hud_top_y:
                overlay[y, x] = (128, 0, 128, 120)

            # Пол
            elif (
                    np.sum(np.abs(pixel[:3] - floor_color[:3]))
                    < FLOOR_THRESHOLD
                    ):
                overlay[y, x] = (0, 0, 255, 100)

            # Потолок
            elif (
                    np.sum(np.abs(pixel[:3] - ceiling_color[:3]))
                    < CEILING_THRESHOLD
                    ):
                overlay[y, x] = (255, 0, 0, 100)

            # Стены считаем как остальные пиксели
            else:
                overlay[y, x] = (0, 255, 0, 80)

    # Накладываем оверлей
    result = Image.alpha_composite(
        Image.fromarray(pixels, 'RGBA'),
        Image.fromarray(overlay, 'RGBA')
        )

    # Легенда
    draw_result = ImageDraw.Draw(result)
    legend_x = width - 200
    legend_y = 10
    line_height = 25
    draw_result.rectangle(
        [legend_x, legend_y, width - 10, legend_y + 4 * line_height],
        fill=(0, 0, 0, 150)
        )

    # Цвета надписей соответствуют цветам границ зон
    font_type = ImageFont.truetype('arial.ttf', 20)
    draw_result.text(
        (legend_x + 10, legend_y),
        'HUD', fill=(128, 0, 128, 255),
        font=font_type
        )
    draw_result.text(
        (legend_x + 10, legend_y + line_height),
        'Пол', fill=(0, 0, 255, 255),
        font=font_type
        )
    draw_result.text(
        (legend_x + 10, legend_y + 2 * line_height),
        'Потолок', fill=(255, 0, 0, 255),
        font=font_type
        )
    draw_result.text(
        (legend_x + 10, legend_y + 3 * line_height),
        'Стены', fill=(0, 255, 0, 255),
        font=font_type
        )

    save_path = os.path.join(directory_path, 'highlighted_' + filename)
    result.save(save_path, 'PNG')
    print(f'Результат сохранен в файл -> {save_path}')


if __name__ == '__main__':
    directory_path = os.path.dirname(os.path.abspath(__file__))
    filename = (
        input('Введите имя файла с расширением, например, wolf_1.png -> ')
        .strip()
        )
    file_path = os.path.join(directory_path, filename)
    try:
        highlight_zones(file_path)
    except FileNotFoundError:
        print(f'Не найдено изображение по адресу -> {file_path}')
