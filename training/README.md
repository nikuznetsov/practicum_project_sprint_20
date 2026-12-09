# Воспроизведение подготовки модели

Этот каталог относится к авторскому решению. Студент получает готовую модель и не выполняет обучение.

`concrete.csv` получен из `Concrete_Data.xls` набора I-Cheng Yeh, [Concrete Compressive Strength, UCI](https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength), DOI [10.24432/C5PK67](https://doi.org/10.24432/C5PK67), лицензия [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Столбцы переименованы в имена API, возраст приведён к целым дням. Все 1030 исходных строк сохранены. Дубликаты удаляются перед разделением внутри скрипта.

Для воспроизведения используйте Python 3.11 и зависимости из корневого `requirements.txt`. Из корня авторского решения выполните:

```bash
python -m pip install -r requirements.txt
python training/train_model.py
```

Скрипт сохраняет модель `concrete_strength_pipeline.joblib`, четыре файла примеров и `training/metrics.json`. Он использует только CSV из этого каталога, не загружает данные из сети и не подбирает параметры по тестовой выборке. Версии библиотек и `random_state=42` закреплены. Контрольные запросы выбраны из тестовой части, включая пример с ненулевой золой и образец с высокой измеренной прочностью.

Для исходного ZIP UCI SHA-256: `dad85d14de8aee4e07479daa774e6b569a313715b71a3b92c95a07cf91c2c9a7`. SHA-256 CSV и модели, размеры выборок и фактические метрики находятся в `metrics.json`.
