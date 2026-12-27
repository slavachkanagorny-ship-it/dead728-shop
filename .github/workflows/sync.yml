import json
import re
from playwright.sync_api import sync_playwright

PRODUCTS_URL = "https://playerok.com/profile/dead728/products"
REVIEWS_URL = "https://playerok.com/profile/dead728/reviews"
OUTPUT_FILE = "products.json"

def main():
    products = []
    seen = set()
    rating_info = {"rating": "5.0", "reviews_count": 0}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            locale="ru-RU",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(PRODUCTS_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(5000)

            print("PAGE TITLE:", page.title())
            print("PAGE URL:", page.url)

            for _ in range(5):
                page.mouse.wheel(0, 2000)
                page.wait_for_timeout(700)

            print("ALL LINKS:", page.locator("a").count())
            cards = page.locator("a[href*='/products/']")
            count = cards.count()
            print("PRODUCT LINKS:", count)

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
                        "category": "Все",
                        "badge": "АВТОВЫДАЧА 24/7"
                    })
        except Exception as e:
            print("Ошибка сбора товаров:", e)

        try:
            page.goto(REVIEWS_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(3000)
            body_text = page.inner_text("body")
            r_match = re.search(r"\b([1-5]\.\d)\b", body_text)
            if r_match:
                rating_info["rating"] = r_match.group(1)
            c_match = re.search(r"(\d[\d\s]*)\s*(?:отзыв|оценок|оценки|review)", body_text, re.IGNORECASE)
            if c_match:
                rating_info["reviews_count"] = int(c_match.group(1).replace(" ", ""))
        except Exception as e:
            print("Ошибка сбора отзывов:", e)

        browser.close()

    data = {
        "rating": rating_info["rating"],
        "reviews_count": rating_info["reviews_count"],
        "products": products
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Товаров: {len(products)}, Рейтинг: {rating_info['rating']}, Отзывов: {rating_info['reviews_count']}")

if __name__ == "__main__":
    main()
