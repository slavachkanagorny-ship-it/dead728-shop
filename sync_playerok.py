import json
import re
from playwright.sync_api import sync_playwright

PROFILE_URL = "https://playerok.com/profile/dead728/products"
OUTPUT_FILE = "products.json"

def main():
    products = []
    seen = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(locale="ru-RU")
        page.goto(PROFILE_URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)

        for _ in range(5):
            page.mouse.wheel(0, 2000)
            page.wait_for_timeout(800)

        cards = page.locator("a[href*='/products/']")
        count = cards.count()

        for i in range(count):
            card = cards.nth(i)
            href = card.get_attribute("href") or ""
            if not href or href in seen:
                continue
            seen.add(href)

            full_url = href if href.startswith("http") else f"https://playerok.com{href}"
            text = (card.inner_text() or "").strip()

            price_match = re.search(r"(\d[\d\s]*)\s*₽", text)
            price = int(price_match.group(1).replace(" ", "")) if price_match else 0

            lines = [ln.strip() for ln in text.splitlines() if ln.strip() and "₽" not in ln]
            title = max(lines, key=len) if lines else "Товар dead728 shop"

            img = card.locator("img").first
            image_url = img.get_attribute("src") if img.count() > 0 else ""

            if title and price > 0:
                products.append({
                    "id": i + 1,
                    "title": title,
                    "price": price,
                    "image": image_url,
                    "link": full_url,
                    "category": "Все"
                })

        browser.close()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(f"Сохранено товаров: {len(products)}")

if __name__ == "__main__":
    main()
