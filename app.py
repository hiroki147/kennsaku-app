from flask import Flask, request
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote

app = Flask(__name__)

# ホーム（検索フォーム）
@app.route("/")
def index():
    return """
    <h1>超軽量検索プロキシ 🔎</h1>
    <form action="/search" method="GET">
      <input name="q" placeholder="キーワード入れてね…" required>
      <button type="submit">検索</button>
    </form>
    """

# 検索処理
@app.route("/search")
def search():
    query = request.args.get("q", "")
    if not query:
        return "キーワードを入れてね〜😊"

    search_url = "https://html.duckduckgo.com/html/"

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; SimpleLightSearch/1.0)"
    }
    params = {"q": query}

    # DuckDuckGo から検索結果 HTML を取得
    res = requests.get(search_url, headers=headers, params=params)
    html = res.text

    soup = BeautifulSoup(html, "html.parser")

    html_output = f"<h2>🔍 検索結果：「{query}」</h2>"
    html_output += "<ul>"

    for a in soup.select("a.result__a"):
        raw_href = a.get("href")

        # DuckDuckGo の中継リンク -> 実際のURLを取り出す
        real_url = raw_href
        parsed = urlparse(raw_href)
        qs = parse_qs(parsed.query)

        if "uddg" in qs:
            real_url = unquote(qs["uddg"][0])

        title = a.get_text(strip=True)
        if real_url and real_url.startswith("http"):
            html_output += f'<li><a href="{real_url}" target="_blank">{title}</a></li>'

    html_output += "</ul>"
    html_output += '<p><a href="/">🔙 新しい検索</a></p>'

    return html_output

if __name__ == "__main__":
    # 🚀 0.0.0.0 で公開 + 任意のポート
    app.run(host="0.0.0.0", port=5000, debug=True)
