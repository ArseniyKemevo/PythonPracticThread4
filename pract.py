import os
import time
from multiprocessing import Pool
from PIL import Image, ImageDraw


def create_test_images(count=10, directory="source_images"):
    """Создает тестовые изображения, если их еще нет."""
    if not os.path.exists(directory):
        os.makedirs(directory)

    print(f"Генерация {count} тестовых изображений в папку '{directory}'...")
    for i in range(count):
        img = Image.new("RGB", (1200, 1200), color=(i * 20 % 255, 100, 150))
        draw = ImageDraw.Draw(img)
        draw.rectangle([100, 100, 500, 500], fill="yellow")
        draw.text((120, 120), f"IMG {i}", fill="black")

        img.save(os.path.join(directory, f"img_{i}.jpg"))
    print("Тестовые изображения готовы!\n")


def process_single_image(args):
    """Функция принимает кортеж аргументов, чтобы её было удобно передавать в Pool.map"""
    filename, source_dir, output_dir = args

    source_path = os.path.join(source_dir, filename)
    output_path = os.path.join(output_dir, f"out_{filename}")

    with Image.open(source_path) as img:
        img = img.rotate(-90, expand=True)  
        img = img.resize((800, 600), Image.LANCZOS)  
        img = img.convert("L")  
        img.save(output_path)


if __name__ == "__main__":
    SOURCE_DIR = "source_images"
    OUTPUT_DIR = "processed"
    NUM_IMAGES = 200  

    create_test_images(count=NUM_IMAGES, directory=SOURCE_DIR)
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    files = [f for f in os.listdir(SOURCE_DIR) if f.endswith(".jpg")]

    tasks = [(filename, SOURCE_DIR, OUTPUT_DIR) for filename in files]

    print("Запуск последовательной обработки...")
    start_time = time.time()

    for task in tasks:
        process_single_image(task)

    sequential_time = time.time() - start_time
    print(f"Последовательная обработка завершена за: {sequential_time:.4f} сек.\n")

    print("Запуск многопроцессорной обработки...")
    start_time = time.time()

    with Pool() as pool:
        pool.map(process_single_image, tasks)

    parallel_time = time.time() - start_time
    print(f"Многопроцессорная обработка завершена за: {parallel_time:.4f} сек.\n")

    print("-" * 40)
    if sequential_time > parallel_time:
        speedup = sequential_time / parallel_time
        print(f"Ускорение благодаря multiprocessing: в {speedup:.2f} раз(а)!")
    else:
        print(
            "Многопроцессорность не дала выигрыша. (Возможно, картинок слишком мало)."
        )