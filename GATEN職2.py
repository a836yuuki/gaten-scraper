# =========================================
# GATEN職スクレイピング 修正版
# =========================================
# 修正内容：
#   1. 重複コード削除（会社名取得の予備処理が2回あった）
#   2. 変数名の衝突修正（links → anchor_tags）
#   3. href が None のときのクラッシュ対策
#   4. ChromeDriver の自動管理に対応（webdriver-manager）
# =========================================

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
import pandas as pd
import time
import random

# -------------------------
# ChromeDriver 自動管理
# ※ 初回は pip install webdriver-manager が必要
# -------------------------
try:
    from webdriver_manager.chrome import ChromeDriverManager
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
except ImportError:
    # webdriver-manager が入っていない場合は従来通り
    driver = webdriver.Chrome()

# -------------------------
# 設定
# -------------------------

LIMIT = 50
WAIT_MIN = 2
WAIT_MAX = 4

data = []
page = 1

# -------------------------
# 一覧ページ巡回
# -------------------------

while True:

    url = f"https://gaten.info/list?page={page}"
    print("ページ:", url)

    driver.get(url)
    time.sleep(3)

    jobs = driver.find_elements(By.XPATH, "//a[contains(text(),'詳細を見る')]")

    if len(jobs) == 0:
        break

    links = []
    for job in jobs:
        link = job.get_attribute("href")
        links.append(link)

    # -------------------------
    # 詳細ページ処理
    # -------------------------

    for link in links:

        driver.get(link)
        time.sleep(random.uniform(WAIT_MIN, WAIT_MAX))

        page_source = driver.page_source

        if "人間であることを確認" in page_source:
            print("人間確認 → スキップ")
            continue

        # -------------------------
        # 会社名
        # -------------------------

        name = ""

        # ①メイン：h5タグから会社名を探す
        try:
            texts = driver.find_elements(By.CSS_SELECTOR, "h5.detail-inner-content-title")
            for t in texts:
                text = t.text.strip()
                if any(x in text for x in ["株式会社", "有限会社", "合同会社", "合資会社", "合名会社"]):
                    name = text
                    break
        except Exception:
            pass

        # ②予備：会社紹介欄から取得（修正：重複を1回にまとめた）
        if name == "":
            try:
                text = driver.find_element(By.CSS_SELECTOR, "div.president-think").text
                if "【タイトル】" in text:
                    name = text.split("【タイトル】")[-1].strip()
            except Exception:
                pass

        # -------------------------
        # 郵便番号 + 住所
        # -------------------------

        postcode = ""
        address = ""

        try:
            rows = driver.find_elements(By.CSS_SELECTOR, "span.detail-company-info-text")
            for r in rows:
                text = r.text.replace("〒", "").strip()
                if "-" in text:
                    parts = text.split("\n")
                    if len(parts) >= 2:
                        postcode = parts[0].strip()
                        address = parts[1].strip()
                    else:
                        parts = text.split()
                        postcode = parts[0]
                        address = " ".join(parts[1:])
                    break
        except Exception:
            pass

        # -------------------------
        # 会社URL（修正：変数名を anchor_tags に変更 + None チェック追加）
        # -------------------------

        site = ""

        try:
            anchor_tags = driver.find_elements(By.CSS_SELECTOR, "span.detail-company-info-text a")
            for a in anchor_tags:
                href = a.get_attribute("href")
                # 修正：href が None のときの startswith() エラーを防ぐ
                if href and href.startswith("http"):
                    site = href
                    break
        except Exception:
            site = ""

        # -------------------------
        # 保存
        # -------------------------

        data.append({
            "会社名": name,
            "郵便番号": postcode,
            "住所": address,
            "会社URL": site,
            "GATEN_URL": link
        })

        print(len(data), name)

        if LIMIT and len(data) >= LIMIT:
            break

    if LIMIT and len(data) >= LIMIT:
        break

    page += 1

# -------------------------
# CSV保存
# -------------------------

df = pd.DataFrame(data)
df.to_csv("gaten_list.csv", index=False, encoding="utf-8-sig")

print("取得完了:", len(data))

driver.quit()
