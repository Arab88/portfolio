"""Build data/phones.csv from the raw Ozon.kz scrape of smartphones.

    python prepare_data.py <folder with smartphones_results_over.json>

The raw file holds product titles, links and seller names, so it is not shared.
The output keeps only the price, the claimed specifications and the brand.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from ozon_dataset import MIN_PRICE, RAW_FILES, load_category

# Ozon puts a registered brand first in the title ("Xiaomi Смартфон ...").
# A title that starts with the product type itself has no registered brand.
GENERIC_FIRST_WORDS = {"смартфон", "телефон", "мобильный", ""}
BRANDS = {
    "apple": "Apple", "samsung": "Samsung", "xiaomi": "Xiaomi", "redmi": "Xiaomi", "poco": "Xiaomi",
    "honor": "Honor", "huawei": "Huawei", "tecno": "Tecno", "infinix": "Infinix", "realme": "realme",
    "oppo": "OPPO", "vivo": "vivo", "iqoo": "vivo", "google": "Google", "oneplus": "OnePlus",
}
REFURBISHED_PREFIX = "восстановленный"


def build(raw_dir):
    phones = load_category(raw_dir, "smartphone")
    raw = json.load(open(Path(raw_dir) / RAW_FILES["smartphone"], encoding="utf8"))
    specs = pd.DataFrame([item.get("Characteristics") or {} for item in raw])

    title = phones["name"].fillna("").str.strip().str.lower()
    phones["refurbished"] = title.str.startswith(REFURBISHED_PREFIX) | (specs["Восстановленный"] == "Да")
    first_word = title.str.replace(rf"^{REFURBISHED_PREFIX}\s+", "", regex=True).str.split().str[0].fillna("").str.strip('",')
    phones["brand"] = np.where(first_word.isin(GENERIC_FIRST_WORDS), "No brand",
                               first_word.map(BRANDS).fillna("Other brand"))
    phones["version"] = specs["Версия смартфона"]

    phones = phones[phones["price"].notna() & (phones["price"] >= MIN_PRICE)].drop_duplicates("article")
    columns = ["price", "brand", "refurbished", "version", "ram_gb", "storage_gb",
               "main_cam_mp", "battery_mah", "screen_diag"]
    return phones[columns].reset_index(drop=True)


if __name__ == "__main__":
    out = build(sys.argv[1])
    Path("data").mkdir(exist_ok=True)
    out.to_csv("data/phones.csv", index=False, encoding="utf-8")
    print(out.shape, out["brand"].value_counts().to_dict())
