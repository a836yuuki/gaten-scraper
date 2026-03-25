# GATEN職 求人スクレイパー

## 概要
GATEN職（gaten.info）の求人情報をSeleniumで自動収集し、CSVに保存するツールです。

## 使用技術
- Python 3.x
- Selenium
- pandas
- webdriver-manager

## 機能
- 求人一覧ページを自動巡回
- 会社名・郵便番号・住所・会社URLを取得
- CSV形式で出力

## 実行方法
```bash
pip install selenium pandas webdriver-manager
python GATEN職2.py
```

## 出力
`gaten_list.csv` に以下の項目を保存します。

| カラム名 | 内容 |
|----------|------|
| 会社名 | 企業名 |
| 郵便番号 | 郵便番号 |
| 住所 | 所在地 |
| 会社URL | 企業サイト |
| GATEN_URL | 求人ページURL |
