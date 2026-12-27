import json
import re
from playwright.sync_api import sync_playwright

PRODUCTS_URL = "https://playerok.com/profile/dead728/products"
REVIEWS_URL = "https://playerok.com/profile/dead728/reviews"
OUTPUT_FILE = "products.json"

def clean_int(text):
    digits = re.sub(r"\D+", "", text or "")
    return int(digits) if digits else 0

def main():
    products = []
    seen = set()
    rating_info = {"rating": "4.9", "reviews_count": 0}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            locale="ru-RU",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        # 1. Сбор товаров
        try:
            page.goto(PRODUCTS_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(4000)

            for _ in range(6):
                page.mouse.wheel(0, 2500)
                page.wait_for_timeout(700)

            cards = page.locator("a[href*='/products/']")
            count = cards.count()
            print("PRODUCT LINKS:", count)

            # Выведем текст первой карточки для диагностики на всякий случай
            if count > 0:
                print("SAMPLE CARD TEXT:", repr((cards.first.inner_text() or "").strip()))

            for i in range(count):
                card = cards.nth(i)
                href = card.get_attribute("href") or ""
                if not href or href in seen or "/profile/" in href:
                    continue
                seen.add(href)

                full_url = href if href.startswith("http") else f"https://playerok.com{href}"
                text = (card.inner_text() or "").strip()

                # Ищем цену (с ₽, руб, или просто число в начале/строке)
                price_match = re.search(r"(\d[\d\s\u00a0]*)\s*(?:₽|руб|р\.)", text, re.IGNORECASE)
                price = clean_int(price_match.group(1)) if price_match else 0

                lines = [
                    ln.strip() for ln in text.splitlines()
                    if ln.strip() and "₽" not in ln and not re.fullmatch(r"[\d\s\u00a0]+", ln.strip())
                ]
                title = max(lines, key=len) if lines else "Товар dead728 shop"

                img = card.locator("img").first
                image_url = ""
                if img.count() > 0:
                    image_url = img.get_attribute("src") or img.get_attribute("data-src") or ""

                if title and len(title) > 2:
                    products.append({
                        "id": len(products) + 1,
                        "title": title,
                        "price": price,
                        "image": image_url,
                        "link": full_url,
                        "category": "Все",
                        "badge": "АВТОВЫДАЧА 24/7"
                    })
        except Exception as e:
            print("Ошибка сбора товаров:", e)

        # 2. Сбор рейтинга и количества отзывов
        try:
            page.goto(REVIEWS_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(3000)
            body_text = page.inner_text("body")

            r_match = re.search(r"\b([1-5]\.\d)\b", body_text)
            if r_match:
                rating_info["rating"] = r_match.group(1)

            c_match = re.search(r"(\d[\d \t\u00a0]*)\s*(?:отзыв|оценок|оценки|review)", body_text, re.IGNORECASE)
            if c_match:
                rating_info["reviews_count"] = clean_int(c_match.group(1))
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
