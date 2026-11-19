"""Build the modelling dataset from the raw Ozon.kz scrape (data/raw/categories/*.json).

Only rows with a REAL scraped price are kept (no imputation of the target).
Run:  python ozon_dataset.py  ->  data/ozon_kz_dataset.json (+ .csv copy)
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

RAW_FILES = {
    "laptop": "laptop_results_over.json",
    "smartphone": "smartphones_results_over.json",
    "tablet": "tablets_results_over.json",
}
MIN_PRICE = 5000  # KZT; below this the listing is an accessory/typo, not a device


def num(x):
    """First number in a string ('8 ГБ' -> 8.0, '1 ТБ' -> 1024.0, '2,4' -> 2.4)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return np.nan
    s = str(x).replace(" ", "").replace(" ", "").replace(",", ".")
    m = re.search(r"\d+(?:\.\d+)?", s)
    if not m:
        return np.nan
    v = float(m.group())
    if "ТБ" in s:
        v *= 1024
    elif "МБ" in s:
        v /= 1024
    return v


def resolution(s):
    m = re.match(r"\s*(\d{3,5})\s*[xх×]\s*(\d{3,5})", str(s))
    return (float(m.group(1)), float(m.group(2))) if m else (np.nan, np.nan)


def os_group(s):
    s = str(s).lower()
    for key, name in [("windows", "windows"), ("mac", "macos"), ("ios", "ios"), ("android", "android"),
                      ("linux", "linux"), ("harmony", "harmonyos"), ("без", "none")]:
        if key in s:
            return name
    return "other" if s != "nan" else np.nan


def first(ch, *keys):
    for k in keys:
        if k in ch.columns:
            return ch[k]
    return pd.Series(np.nan, index=ch.index)


def load_category(raw_dir, cat):
    raw = pd.DataFrame(json.load(open(Path(raw_dir) / RAW_FILES[cat], encoding="utf8")))
    ch = pd.DataFrame(raw["Characteristics"].map(lambda x: x or {}).tolist())
    df = pd.DataFrame({"category": cat, "url": raw["URL"], "name": raw["Name"]})
    df["article"] = ch["Артикул"]
    df["price"] = pd.to_numeric(raw["Price"].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce")
    df["rating"] = pd.to_numeric(raw["Rating"], errors="coerce")
    df["reviews"] = pd.to_numeric(raw["Reviews"], errors="coerce").fillna(0)  # no reviews block = 0 reviews
    df["seller_rating"] = pd.to_numeric(raw["Seller Rating"], errors="coerce")
    df["name_len"] = raw["Name"].fillna("").astype(str).str.len()
    # brand = first word of the title, skipping the generic product-type word ("Смартфон Honor X9" -> honor)
    generic = {"смартфон", "планшет", "ноутбук", "игровой", "электронная", "умный"}
    df["brand"] = raw["Name"].fillna("").astype(str).map(
        lambda s: next((t.lower() for t in s.split() if t.lower().strip('",') not in generic), "other"))

    df["screen_diag"] = first(ch, "Диагональ экрана, дюймы").map(num)
    df["ram_gb"] = first(ch, "Оперативная память").map(num)
    df["storage_gb"] = first(ch, "Общий объем SSD, ГБ", "Встроенная память", "Встроенная память,  ГБ").map(num)
    df["cores"] = first(ch, "Число ядер процессора").map(num)
    df["ghz"] = first(ch, "Частота процессора, ГГц").map(num)
    df["hz"] = first(ch, "Макс. частота обновления, Гц", "Частота обновления экрана, Гц").map(num)
    df["battery_mah"] = first(ch, "Емкость аккумулятора, мАч").map(num)
    df["battery_wh"] = first(ch, "Емкость аккумулятора, Втч").map(num)
    w = first(ch, "Вес, кг", "Вес товара, г").map(num)
    df["weight_g"] = w * 1000 if cat == "laptop" else w
    wh = first(ch, "Разрешение экрана").map(resolution)
    df["res_w"], df["res_h"] = wh.str[0], wh.str[1]
    df["main_cam_mp"] = first(ch, "Разрешение основной камеры, Мпикс").map(num)
    df["front_cam_mp"] = first(ch, "Разрешение фронтальной (селфи) камеры, Мпикс").map(num)
    df["year"] = first(ch, "Год анонсирования").map(num)
    df["bluetooth"] = first(ch, "Модуль связи Bluetooth").map(num)
    df["os"] = first(ch, "Операционная система").map(os_group)
    df["cpu_brand"] = first(ch, "Бренд процессора").str.lower()
    df["gpu_brand"] = first(ch, "Бренд графического процессора").str.lower()
    df["matrix"] = first(ch, "Технология матрицы").str.lower()
    df["country"] = first(ch, "Страна-изготовитель")
    return df


def build(raw_dir="data/raw/categories"):
    df = pd.concat([load_category(raw_dir, c) for c in RAW_FILES], ignore_index=True)
    n_raw = len(df)
    df = df[df["price"].notna() & (df["price"] >= MIN_PRICE)]
    df = df.drop_duplicates(subset=["category", "article"])
    # engineered features
    df["pixels_mp"] = df["res_w"] * df["res_h"] / 1e6
    df["ppi"] = np.sqrt(df["res_w"] ** 2 + df["res_h"] ** 2) / df["screen_diag"]
    df["log_reviews"] = np.log1p(df["reviews"])
    # sanity limits: physically impossible values -> missing (imputed later inside the CV pipeline)
    df.loc[~df["ram_gb"].between(1, 128), "ram_gb"] = np.nan
    df.loc[~df["storage_gb"].between(16, 8192), "storage_gb"] = np.nan
    df.loc[~df["ppi"].between(50, 1000), "ppi"] = np.nan
    for c in ["brand", "country"]:  # rare levels -> 'other' (fewer dummy columns)
        top = df[c].value_counts()
        df[c] = df[c].where(df[c].isin(top[top >= 40].index), "other")
    # ethics: no product links, titles or article numbers in the shared dataset (they point to one shop/listing);
    # an anonymous id of identical titles is kept only for the grouped train/test check
    df["title_group"] = pd.factorize(df["name"].str.lower().str.replace(r"[^a-zа-я0-9]", "", regex=True))[0]
    df = df.drop(columns=["url", "name", "article"])
    print(f"raw rows {n_raw} -> with real price {len(df)}")
    return df.reset_index(drop=True)


if __name__ == "__main__":
    out = build()
    Path("data").mkdir(exist_ok=True)
    out.to_json("data/ozon_kz_dataset.json", orient="records", force_ascii=False, indent=0)  # one object per product, keys = columns
    out.to_csv("data/ozon_kz_dataset.csv", index=False, encoding="utf-8")
    print(out.shape)
