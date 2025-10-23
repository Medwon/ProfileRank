# BodyEst — Сбор анкет и оценка телосложения

Локальный пайплайн для сбора анкет из VK и Telegram, анализа фотографий (MediaPipe Pose, human parsing, Face-to-BMI, эстетический фильтр CLIP) и экспорта результатов в Excel.

## Возможности
- Сбор профилей: VK (официальное API), Telegram (Telethon)
- Фильтры: пол, возраст, статус, регион
- Анализ фото: full-body приоритет, фрагменты, fallback лицо
- Эстетический фильтр качества фото (CLIP-based)
- Скоринг телосложения `body_score_1_10` и уверенности `confidence_1_10`
- Экспорт в Excel: листы «Все анкеты» и «Отобранные»
- Утилита `profile_opener.py` для открытия топ-профилей в браузере

## Требования
- Python 3.10+
- Windows/Linux/macOS, без внешних платных сервисов

## Установка
```bash
python -m venv .venv
# Windows PowerShell
. .venv\Scripts\Activate.ps1
# Linux/macOS:
# . .venv/bin/activate
pip install -r requirements.txt
```

## Переменные окружения
Создайте файл `.env` в корне:
```
# VK
VK_API_TOKEN=vk1.a.********
VK_API_VERSION=5.199

# Telegram
TG_API_ID=123456
TG_API_HASH=0123456789abcdef0123456789abcdef
TG_SESSION=bodyest
```

## Запуск пайплайна
```bash
python run_pipeline.py \
  --sources vk tg \
  --gender f \
  --age_min 20 --age_max 35 \
  --status single,actively_searching \
  --country RU --region "Санкт-Петербург" \
  --min_body 4 --max_body 8 \
  --min_conf 5 \
  --limit 300 \
  --out data/output.xlsx
```

## Выгрузка и просмотр профилей
- Результаты сохраняются в Excel на два листа: «Все анкеты» и «Отобранные».
- Открыть топ-профили (по body_score и confidence):
```bash
python profile_opener.py --xlsx data/output.xlsx --top 20
```

## Структура
```
bodyest/
  __init__.py
  config.py
  types.py
  utils.py
  collectors/
    __init__.py
    base.py
    vk.py
    tg.py
  vision/
    __init__.py
    pose.py
    fragments.py
    face_bmi.py
    aesthetic.py
  scoring/
    __init__.py
    scorer.py
  export/
    __init__.py
    excel.py
run_pipeline.py
profile_opener.py
```

## Лицензии и модели
- MediaPipe, OpenCV, PyTorch — open-source
- Telethon — open-source
- CLIP и open_clip — open-source
- Модели Face-to-BMI и human parsing — использовать открытые веса; при первом запуске будут загружены автоматически.

