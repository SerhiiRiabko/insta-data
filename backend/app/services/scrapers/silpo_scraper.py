"""
Silpo scraper (silpo.ua) - Ukraine.

Server-rendered (Angular Universal - `_ngcontent-serverapp-*` markers in the
DOM) - but a plain aiohttp GET gets HTTP 403 even with realistic
Accept/Accept-Language headers, while a real Playwright-driven browser loads
the page fine every time. Most likely a TLS/JA3 fingerprint check rather than
a header check (no Cloudflare interstitial page is shown, unlike АТБ) -
either way, Playwright is what actually works, so that's what this uses.

Since ~2026-11 silpo.ua answers the VPS's headless Playwright with a
Cloudflare "Just a moment..." challenge (403) too. On that, the scraper
switches to a real headed Chrome (real_chrome.py, the АТБ approach), which
clears it in a few seconds.

Each product card's link has a rich, human-readable `aria-label` with all the
pricing info baked in - two formats observed:
  - On promo:    "<name>, <weight>, стара ціна <old> гривень, знижка <pct>%, нова ціна <new> гривень"
  - Regular:     "<name>; <weight>; <price> грн"
Parsing the aria-label is simpler and more robust than reverse-engineering
Silpo's internal `sf-ecom-api.silpo.ua` branch-scoped JSON API, which returns
category metadata but not a confirmed product-listing shape.
"""

import asyncio
import logging
import re
from typing import List, Optional

from app.services.base_scraper import BaseScraper, ScrapedProduct

logger = logging.getLogger(__name__)

CATEGORIES = [
    ("ovochi-4808", "Овочі"),
    ("frukty-4791", "Фрукти"),
    ("moloko-vershky-237", "Молочка"),
    ("yogurty-deserty-235", "Молочка"),
    ("syry-1468", "Сири"),
    ("m-iaso-4411", "М'ясо і риба"),
    ("ryba-4430", "М'ясо і риба"),
    # m-iaso-4411 only surfaces its first ~60 items on load (mostly promo
    # items) - pork/beef cuts like ribs live further down and were missed
    # entirely. Found via site nav.
    ("svynyna-4413", "М'ясо і риба"),
    ("yalovychyna-ta-teliatyna-4414", "М'ясо і риба"),
    ("khlibobulochni-vyroby-5122", "Хлібобулочні вироби"),
    ("napoi-52", "Напої"),
    ("solodoshchi-498", "Солодощі та снеки"),
    # Whole grocery aisles that weren't covered at all before (found via
    # site nav) - pantry staples, canned goods, frozen food, deli meats, eggs.
    ("bakaliia-i-konservy-4870", "Бакалія"),
    ("zamorozhena-produktsiia-264", "Заморожені продукти"),
    ("kovbasni-vyroby-i-m-iasni-delikatesy-4731", "М'ясо і риба"),
    ("yaitsia-528", "Молочка"),
    ("alkogol-22", "Алкоголь"),
    # Whole product groups that weren't covered at all before, not just
    # more food (found via site nav).
    ("dytiachi-tovary-449", "Дитячі товари"),
    ("osobysta-gigiiena-5266", "Особиста гігієна"),
    ("pobutova-khimiia-4588", "Побутова хімія"),
    ("dlia-tvaryn-653", "Зоотовари"),
]

# "Ім'я, 500г, стара ціна 199 гривень, знижка 30%, нова ціна 139.3 гривень"
PROMO_RE = re.compile(
    r"^(?P<name>.+?),\s*(?P<weight>[^,]+),\s*"
    r"стара ціна\s+(?P<old>[\d.,]+)\s*гривень?,\s*"
    r"знижка\s+\d+%,\s*"
    r"нова ціна\s+(?P<new>[\d.,]+)\s*гривень?$",
    re.IGNORECASE,
)
# "Ім'я; 500г; 61.49 грн"
REGULAR_RE = re.compile(
    r"^(?P<name>.+?);\s*(?P<weight>[^;]+);\s*(?P<price>[\d.,]+)\s*грн\.?$",
    re.IGNORECASE,
)

# Category pages paginate via ?page=N (confirmed live, up to 14 pages on
# some categories) - capped to bound total scrape time. See varus_scraper.py
# for the same pattern/reasoning.
MAX_PAGES_PER_CATEGORY = 2
MIN_ITEMS_FOR_NEXT_PAGE = 20

# Categories genuinely sold by weight (as opposed to a fixed-SKU package) -
# see the per-100g note in _parse_item.
WEIGHED_CATEGORIES = {"Овочі", "Фрукти", "М'ясо і риба"}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


CARD_SELECTOR = "a.product-card__link[aria-label]"
EXTRACT_JS = """
(elements) => elements.map(el => ({
    label: el.getAttribute('aria-label'),
    href: el.getAttribute('href'),
    img: el.querySelector('img') ? el.querySelector('img').getAttribute('src') : null,
}))
"""
# The same extraction for Selenium's execute_script.
EXTRACT_JS_SELENIUM = (
    f"return ({EXTRACT_JS})(Array.from(document.querySelectorAll('{CARD_SELECTOR}')));"
)


class SilpoScraper(BaseScraper):
    """Scrapes real grocery prices from silpo.ua (Ukraine)."""

    def __init__(self, category_limit: Optional[int] = None):
        super().__init__(
            name="Сільпо",
            base_url="https://silpo.ua",
            max_retries=2,
            timeout=25,
        )
        self.categories = CATEGORIES[:category_limit] if category_limit else CATEGORIES

    async def scrape_with_beautifulsoup(self) -> List[ScrapedProduct]:
        return []  # Blocked (HTTP 403) - see module docstring.

    async def scrape_with_playwright(self) -> List[ScrapedProduct]:
        """Headless Playwright first; once silpo.ua answers with a Cloudflare
        challenge (it does for the VPS since ~2026-11), the real headed
        Chrome of real_chrome.py, which clears it like a person would."""
        try:
            results, challenged = await self._scrape_playwright()
        except Exception as e:
            logger.warning(f"[{self.name}] Playwright failed: {e}")
            results, challenged = [], True
        if not challenged:
            return results
        # The challenge can hit mid-way (page 1 loads, page 2 doesn't): a
        # partial Playwright result is dropped and the whole catalog is
        # scraped again in the real browser.
        logger.info(f"[{self.name}] Cloudflare challenge - switching to a real Chrome ({len(results)} partial results dropped)")
        try:
            return await asyncio.to_thread(self._scrape_real_chrome)
        except Exception as e:
            logger.error(f"[{self.name}] Real-Chrome scrape failed: {e}")
            return []

    def _scrape_real_chrome(self) -> List[ScrapedProduct]:
        from app.services.scrapers.real_chrome import open_driver, wait_for

        results: List[ScrapedProduct] = []
        driver = open_driver()
        try:
            driver.set_page_load_timeout(self.timeout + 20)
            for slug, category in self.categories:
                category_count = 0
                for page_num in range(1, MAX_PAGES_PER_CATEGORY + 1):
                    url = f"{self.base_url}/category/{slug}" + (f"?page={page_num}" if page_num > 1 else "")
                    try:
                        driver.get(url)
                        if not wait_for(driver, CARD_SELECTOR, timeout=25):
                            break
                        labels = driver.execute_script(EXTRACT_JS_SELENIUM) or []
                    except Exception as e:
                        logger.warning(f"[{self.name}] Failed to load {url}: {e}")
                        break
                    if not labels:
                        break
                    for item in labels:
                        product = self._parse_item(item, category)
                        if product:
                            results.append(product)
                    category_count += len(labels)
                    if len(labels) < MIN_ITEMS_FOR_NEXT_PAGE:
                        break
                logger.info(f"[{self.name}] {slug}: {category_count} raw items (real Chrome)")
        finally:
            driver.quit()
        logger.info(f"[{self.name}] Real Chrome: {len(results)} products across {len(self.categories)} categories")
        return results

    async def _scrape_playwright(self) -> tuple[List[ScrapedProduct], bool]:
        """(products, hit a Cloudflare challenge)."""
        from playwright.async_api import async_playwright

        from app.services.scrapers.real_chrome import is_challenge

        results: List[ScrapedProduct] = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            try:
                page = await browser.new_page(user_agent=USER_AGENT)
                for slug, category in self.categories:
                    category_count = 0
                    for page_num in range(1, MAX_PAGES_PER_CATEGORY + 1):
                        url = f"{self.base_url}/category/{slug}" + (f"?page={page_num}" if page_num > 1 else "")
                        try:
                            if page.is_closed():
                                # A previous navigation crashed the page - without
                                # this every remaining category would silently
                                # fail too.
                                page = await browser.new_page(user_agent=USER_AGENT)
                            await page.goto(url, timeout=self.timeout * 1000, wait_until="domcontentloaded")
                            if is_challenge(await page.title()):
                                logger.info(f"[{self.name}] Cloudflare challenge on {url}")
                                return results, True
                            await page.wait_for_selector(CARD_SELECTOR, timeout=15000)
                            labels = await page.eval_on_selector_all(CARD_SELECTOR, EXTRACT_JS)
                        except Exception as e:
                            logger.warning(f"[{self.name}] Failed to load {url}: {e}")
                            break

                        if not labels:
                            break  # past the last page

                        for item in labels:
                            product = self._parse_item(item, category)
                            if product:
                                results.append(product)
                        category_count += len(labels)

                        if len(labels) < MIN_ITEMS_FOR_NEXT_PAGE:
                            break  # short page - unlikely to be more after it
                    logger.info(f"[{self.name}] {slug}: {category_count} raw items")
            finally:
                await browser.close()

        logger.info(f"[{self.name}] Playwright: {len(results)} products across {len(self.categories)} categories")
        return results, False

    def _parse_item(self, item: dict, category: str) -> Optional[ScrapedProduct]:
        label = (item.get("label") or "").strip()
        if not label:
            return None

        match = PROMO_RE.match(label)
        if match:
            try:
                price = float(match.group("new").replace(",", "."))
                old_price = float(match.group("old").replace(",", "."))
            except ValueError:
                return None
            name = match.group("name").strip()
            weight = match.group("weight").strip()
        else:
            match = REGULAR_RE.match(label)
            if not match:
                return None
            try:
                price = float(match.group("price").replace(",", "."))
            except ValueError:
                return None
            old_price = None
            name = match.group("name").strip()
            weight = match.group("weight").strip()

        # Weighed produce/meat is priced as a "per 100g" reference (e.g.
        # "Кавун; 100г; 2.00 грн" - 2 грн for a whole watermelon makes no
        # sense, but 20 грн/kg does) - the same convention found on Varus,
        # just without Varus's explicit "за 100 г" wording. Packaged goods
        # in other categories also show a "весг" weight but that's the
        # real package size with a real whole-package price (e.g. "Молоко
        # ..., 900г, ... 44.99 гривень" - genuinely ~45 грн for the carton),
        # so this only applies to the categories that are actually sold by
        # weight, not to every product whose weight happens to say "100г".
        if category in WEIGHED_CATEGORIES and re.match(r'^100\s*г$', weight, re.IGNORECASE):
            price *= 10
            if old_price is not None:
                old_price *= 10
            weight = "1 кг"

        href = item.get("href") or ""
        url = href if href.startswith("http") else f"{self.base_url}{href}"
        image_url = item.get("img")

        return ScrapedProduct(
            name=name,
            price=price,
            old_price=old_price,
            url=url,
            source="Сільпо",
            category=category,
            image_url=image_url,
            unit=weight,
        )
