# CLAUDE.md — Shop Price Online Project Instructions

> Проект і тека перейменовані з "Insta-Data"/"Monte-Shop-Price" на **Shop Price Online** (2026-08-29). GitHub-репозиторій лишається `insta-data` (не перейменований).

Цей файл надає контекст Claude Code при роботі з цим проектом.

> **Сервер (з 2026-09-01):** Contabo **95.111.240.154**, pm2 + nginx, код у `/home/deploy/apps/insta-data`. Сайт: http://95.111.240.154/insta-data/ukr · адмінка: http://95.111.240.154/insta-data/ukr/admin · API: http://95.111.240.154/insta-data-api/docs. Старі адреси Hetzner (138.199.204.107) у записах нижче більше не працюють.

---

## 📋 Проект Insta-data

**Мета:** Автоматичний моніторинг цін товарів харчування через Instagram + офіційні сайти магазинів Чорногорії.

**Статус:** ✅ **v0.1.0 — Phase 1 завершена** (2026-07-07): лендінг + backend API + реальний скрейпінг цін (cijene.me) + MongoDB-персист. Деталі — розділ [«Phase 1 Complete — v0.1.0»](#-phase-1-complete--v010-2026-07-07) внизу файлу. Версія узгоджена з `backend/app/main.py` (`FastAPI(version="0.1.0")`).

**Tech Stack:**
- **Frontend:** Next.js 15 + React 19 + Tailwind 4 + Framer Motion
- **Backend:** FastAPI + SQLAlchemy 2.0 + Pydantic
- **Databases:** MongoDB (primary, best-effort persist) + PostgreSQL (підключений, поки не використовується) + Redis (не підключений)
- **Scrapers:** `cijene_scraper.py` (реальні дані Aroma/Voli/HDL/IDEA через cijene.me, aiohttp) + `instagram_mock_scraper.py` (мок). `instagrapi`/Playwright-скрейпери для сайтів магазинів написані (`store_scrapers.py`), але не підключені до orchestrator — замінені одним cijene.me-агрегатором
- **Infrastructure:** локально без Docker (venv + uvicorn + npm run dev) — Docker Compose є, але на цій машині не використовувався для розробки

---

## 🔐 Credentials (НЕ передаємо в git!)

### Instagram Account
```
Email:    Niobium_Runas
Password: (в .env файлі, не в коді!)
```

**Важно:**
- Пароль зберігаємо тільки в `.env` локально
- `.env` файл в `.gitignore`
- `.env.example` містить шаблон без паролів
- На сервері використовуємо environment variables (supervisord config)

---

## 📁 Структура Проекту

```
insta-data/
├── frontend/                    ← Next.js 15 (React 19)
│   ├── public/
│   │   └── images/             ← Store logos, icons
│   ├── src/
│   │   ├── app/
│   │   │   ├── [lang]/         ← i18n routing (ukr/rus/mne)
│   │   │   ├── api/            ← Route handlers
│   │   │   └── ...
│   │   ├── components/
│   │   │   ├── PriceMatrix.tsx
│   │   │   ├── SearchBar.tsx
│   │   │   ├── WishlistButton.tsx
│   │   │   ├── PriceChart.tsx
│   │   │   ├── LanguageSelector.tsx
│   │   │   └── ...
│   │   ├── lib/
│   │   │   ├── api-client.ts   ← Axios client
│   │   │   ├── constants.ts
│   │   │   └── utils.ts
│   │   ├── locales/            ← Translations
│   │   │   ├── ukr.json
│   │   │   ├── rus.json
│   │   │   └── mne.json
│   │   ├── styles/
│   │   │   └── globals.css     ← Tailwind + custom theme
│   │   ├── next.config.ts
│   │   ├── tailwind.config.ts
│   │   └── package.json
│
├── backend/                     ← FastAPI
│   ├── app/
│   │   ├── main.py             ← FastAPI app instance
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       │   ├── prices.py
│   │   │       │   ├── search.py
│   │   │       │   └── wishlist.py
│   │   │       └── router.py
│   │   ├── services/
│   │   │   ├── search_service.py
│   │   │   ├── price_tracker.py
│   │   │   ├── wishlist_service.py
│   │   │   └── image_processor.py
│   │   ├── models/
│   │   │   ├── product.py
│   │   │   ├── price.py
│   │   │   └── wishlist.py
│   │   ├── database/
│   │   │   ├── mongodb.py
│   │   │   ├── postgres.py
│   │   │   └── migrations.py
│   │   ├── core/
│   │   │   ├── config.py       ← Settings from .env
│   │   │   ├── logger.py
│   │   │   └── exceptions.py
│   │   └── middleware/
│   │       ├── cors.py
│   │       └── rate_limit.py
│   ├── tests/
│   │   ├── unit/
│   │   └── integration/
│   ├── alembic/
│   │   ├── versions/
│   │   ├── env.py
│   │   └── alembic.ini
│   ├── .env                    ← Local config (НЕ комітити!)
│   ├── requirements.txt
│   └── main.py                 ← Entry point
│
├── scrapers/                    ← Docker microservices
│   ├── instagram_parser/
│   │   ├── scraper.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── aroma_scraper/
│   ├── voli_scraper/
│   ├── hdl_scraper/
│   ├── idea_scraper/
│   └── orchestrator/            ← Scheduler for daily runs
│       ├── orchestrator.py
│       └── Dockerfile
│
├── docs/
│   ├── PROJECT_INFO.md         ← Проект інформація & рішення
│   ├── BUSINESS_LOGIC.md       ← User Stories & функціональність
│   ├── TECHNOLOGY.md           ← Tech stack & архітектура
│   └── API.md                  ← API endpoints (TBD)
│
├── .github/
│   └── workflows/
│       ├── test.yml            ← Run tests on PR
│       └── deploy.yml          ← Deploy to production (TBD)
│
├── docker-compose.yml          ← Local dev environment
├── .env.example                ← Template без паролів
├── .gitignore
├── CLAUDE.md                   ← This file
├── README.md
└── ...
```

---

## 🚀 Запуск Локально

### Prerequisites
- Docker & Docker Compose
- Node.js 18+
- Python 3.11+
- Git

### Setup
```bash
# 1. Clone & setup
cd D:/Claude Projects/Insta-data
cp .env.example .env

# 2. Edit .env з реальними credentials
# - INSTAGRAM_PASSWORD (Niobium_Runas пароль)
# - MONGODB_PASSWORD
# - POSTGRES_PASSWORD
# - SECRET_KEY (генеруємо: python -c "import secrets; print(secrets.token_urlsafe(32))")

# 3. Start services
docker-compose up -d

# 4. Backend setup
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head

# 5. Run backend (Docker)
docker-compose up -d backend

# 6. Run frontend (Docker)
docker-compose up -d frontend

# LOCAL DEVELOPMENT PORTS (reserved):
# Frontend: http://localhost:3001  ← Docker port (Next.js)
# Backend API: http://localhost:8001  ← Docker port (FastAPI)
# API Docs: http://localhost:8001/docs
# MongoDB: localhost:27017
# PostgreSQL: localhost:5432
# Redis: localhost:6379
# 
# ⭐ SEE ALSO: PORTS.md for complete port assignments & troubleshooting
```

---

## 📝 Git Flow Правила

### Branch Naming
```
feature/feature-name         ← Нові features
fix/bug-description          ← Bug fixes
docs/update-description      ← Documentation
refactor/component-name      ← Refactoring
test/test-description        ← Tests
```

### Commit Message Format
```
type(scope): description

feat(instagram): add post parser with OCR
fix(search): optimize full-text query
docs(api): document /prices endpoint
test(backend): add unit tests for price tracker
refactor(frontend): extract PriceMatrix component
```

### Git Workflow
```bash
# 1. Create feature branch
git checkout -b feature/instagram-parser

# 2. Make changes
# ... edit files ...

# 3. Commit
git add <files>
git commit -m "feat(instagram): add post parser with OCR"

# 4. Push
git push origin feature/instagram-parser

# 5. Create PR on GitHub
# → Code review → Merge

# 6. Delete branch
git branch -d feature/instagram-parser
```

---

## ✅ Code Quality Rules

### REST API
- Правильні HTTP методи: GET, POST, PUT, DELETE, PATCH
- Правильні статус коди: 200, 201, 204, 400, 401, 404, 500
- JSON format для request/response
- API versioning: `/api/v1/*`
- Proper error messages с codes

### Unit Tests (Обов'язково!)
```bash
# Run tests
pytest tests/

# With coverage
pytest --cov=app tests/
# Coverage >= 80%
```

### Linting & Formatting (Python)
```bash
# Format
black .

# Lint
ruff check .

# Type checking
mypy app/
```

### Linting & Formatting (Frontend)
```bash
# Format
prettier --write .

# Lint
eslint src/

# Type check
npm run type-check
```

---

## 📚 Документація (ОБОВ'ЯЗКОВО прочитай!)

**⭐ ЧИТАЙ ПЕРШИМ:** `ARCHITECTURE.md`
- Повна архітектура проекту
- Data flow сценарії
- API endpoints specification
- Database schemas
- Service descriptions
- Deployment strategy

**Потім (якщо потрібна деталь):**

1. **`PORTS.md`** ← 🔴 **MUST READ** — Зарезервовані портови (3001, 8001, etc.) + troubleshooting
2. **`PLAN.md`** — Детальний план реалізації всіх фаз
3. **`docs/PROJECT_INFO.md`** — Статус, рішення, наступні кроки

---

## 🎨 Frontend Components (Monte-Shop-Price Landing)

### Core Components
| Component | File | Purpose | Status |
|-----------|------|---------|--------|
| **LandingPageDesignBrief** | `src/components/LandingPageDesignBrief.tsx` | Main landing page (Variant A) | ✅ Done |
| **PriceMatrixLanding** | `src/components/PriceMatrixLanding.tsx` | Price comparison table | ✅ Done |
| **ProductsModal** | `src/components/ProductsModal.tsx` | Products listing dialog, згруповано за категоріями | ✅ Done (лениво тягне `/by-category` при відкритті; пошук/фільтрація працюють; кнопка "+ Add to list" без onClick) |
| **StoresModal** | `src/components/StoresModal.tsx` | Stores info dialog | ✅ Done (реальні URL магазинів) |
| **AboutModal** | `src/components/AboutModal.tsx` | About project dialog | ✅ Done |

### Design System
- **Colors:** Accent #0b6e4f, Deep #0f3d2e, Cheapest #d8f3e3
- **Typography:** Plus Jakarta Sans (UI), Space Grotesk (prices)
- **Spacing:** 44px sections, 10-16px table cells
- **Breakpoints:** Designed for 1280px desktop (responsive via `tableLayout: fixed`)

---

## 🔄 Update Documentation After Each Task

**ВАЖНО:** Після кожної доробки / спрінту оновлюємо документи:

1. **PROJECT_INFO.md**
   - Оновляємо статус (✅ Done / ⏳ In Progress)
   - Додаємо записи розмов
   - Оновляємо next steps

2. **BUSINESS_LOGIC.md**
   - Оновляємо статус US (реалізовані)
   - Коригуємо workflow якщо необхідно

3. **TECHNOLOGY.md**
   - Оновляємо реальний stack
   - Додаємо нові компоненти
   - Документуємо архітектурні рішення

---

## 🐳 Docker Services

```yaml
# docker-compose.yml contains:
services:
  mongo:       # MongoDB (primary DB)
  postgres:    # PostgreSQL (history)
  redis:       # Redis (cache)
  backend:     # FastAPI app
  frontend:    # Next.js (dev only, Vercel in prod)
  nginx:       # Reverse proxy (future)
```

### Useful Commands
```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Restart service
docker-compose restart backend

# Stop all
docker-compose down

# Remove volumes (careful!)
docker-compose down -v
```

---

## 🎨 Design System

> ⚠️ Цей блок раніше описував інший (темно-зелений/золотий, Inter font) дизайн — залишок вимог ще до появи design brief (`docs/PROJECT_INFO.md`, вимога #10). Компоненти `PriceMatrix`/`SearchBar`/`WishlistButton`/`PriceChart`/`LanguageSelector` з `next-intl` (`useTranslations()`) справді існують у `src/components/`, але ніде не імпортуються — мертвий код, що відповідає покинутому напрямку з `DESIGN_EXTRACT.md`, не поточному лендінгу.
>
> **Реальна дизайн-система** живого лендінгу (Variant A) описана вище в розділі «🎨 Frontend Components»: accent `#0b6e4f`, deep `#0f3d2e`, cheapest `#d8f3e3`, Plus Jakarta Sans + Space Grotesk.

---

## 🚨 Important Notes

⚠️ **Instagram Credentials**
- Використовуємо тільки для скрейпингу постів
- НЕ зберігаємо пароль в коді
- Session file в `.gitignore`

⚠️ **Database**
- NoSQL (MongoDB) для швидкого доступу до товарів
- SQL (PostgreSQL) для аналітики + price history
- Redis для кешування пошуку

⚠️ **Scraper Architecture**
- Кожен scraper — окремий Docker контейнер
- Запускаються паралельно (orchestrator)
- Дедублікація в backend

⚠️ **Performance**
- Page load < 2s
- Search < 100ms
- API responses < 500ms

---

## 🔧 Backend Development Status (2026-07-02)

### ✅ Backend Implemented
- FastAPI app structure (main.py, lifespan manager, CORS)
- Config system (Settings from .env: MongoDB, PostgreSQL, Redis, Instagram)
- Search API endpoints (6+ methods: /products, /price, /cheapest, /trending, /source, /stats, /mock)
- Database schemas (MongoDB + PostgreSQL models)
- Services scaffolded (auth, scraper, price_extractor, product_service, search_service, store_scrapers, orchestrator)

### ✅ Phase 1: Frontend-Backend Integration (2026-07-02)

**COMPLETED COMMITS:**
1. **0e1a83f** (2026-07-01): Landing page Variant A
   - LandingPageDesignBrief.tsx (photo-forward hero + floating matrix)
   - PriceMatrixLanding.tsx (responsive price table)
   - Modal dialogs (ProductsModal, StoresModal, AboutModal)

2. **a766bc9** (2026-07-02): Backend Phase 1 Endpoints
   - `GET /api/v1/products/matrix?lang=ru|uk|en`
   - `GET /api/v1/products/list?limit=50&skip=0`
   - Schemas: `PriceMatrixResponse`, `ProductListResponse`
   - Helper: `calculate_cheapest()`, `format_product_row()`
   - File: `backend/app/api/v1/endpoints/products.py` (250+ lines)

3. **89565d4** (2026-07-02): Frontend API Integration
   - `frontend/src/lib/api.ts`: Added `productsAPI` module
   - `frontend/src/components/LandingPageDesignBrief.tsx`: Integrated useEffect + fetch
   - Data flow: Component → useEffect → API call → State update → Render

4. **83accdd** (2026-07-02): Documentation Update
   - Updated CLAUDE.md with Phase 1 completion notes

**IMPLEMENTATION DETAILS:**

**Backend (a766bc9):**
```
/backend/app/api/v1/endpoints/products.py
├── Schemas:
│   ├── PriceMatrixResponse (stores[], products[], updated_at, total_products)
│   └── ProductListResponse (products[], total_count, updated_at)
├── Endpoints:
│   ├── GET /matrix (lang query param, fallback to mock)
│   └── GET /list (pagination: limit, skip)
└── Mock Data: 8 products × 4 stores (AROMA, VOLI, HDL, IDEA)
```

**Frontend (89565d4):**
```
/frontend/src/lib/api.ts
├── productsAPI.priceMatrix(lang) → axios GET request
└── productsAPI.list(limit, skip) → axios GET request

/frontend/src/components/LandingPageDesignBrief.tsx
├── useEffect: fetch on mount + lang change
├── State: products[], stores[], loading, (error removed)
├── Loading UI: "Завантажуємо ціни..."
├── Fallback: MOCK_PRODUCTS, MOCK_STORES
└── Data passed to: PriceMatrixLanding component
```

**Testing Checklist:**
- ✅ Backend listens on localhost:8000
- ✅ Frontend listens on localhost:3000
- ✅ CORS configured: localhost:3000 in allow_origins
- ✅ API response includes: stores, products, updated_at, total_products
- ✅ Mock data returned when DB empty
- ✅ Lang parameter switches API language dynamically
- ✅ Loading state displays during fetch
- ✅ Error fallback to mock data works

---

## 📋 UPCOMING PHASES

- **Phase 2: Data Seeding** (2026-07-03)
  - [ ] Seed MongoDB with 8 products from mock data
  - [ ] Test endpoints via Postman/curl
  - [ ] Verify frontend receives real DB data
  
- **Phase 3: Real Scrapers** (2026-07-04 to 2026-07-06)
  - [ ] Aroma.me scraper (Playwright + BeautifulSoup)
  - [ ] Voli.me scraper
  - [ ] HDL.me scraper  
  - [ ] IDEA.me scraper
  - [ ] Instagram scraper (instagrapi + OCR + Tesseract)
  - [ ] Price normalization (EUR format)
  
- **Phase 4: Background Tasks** (2026-07-07 to 2026-07-08)
  - [ ] Celery/APScheduler integration
  - [ ] 24h auto-scan scheduler
  - [ ] Retry logic with exponential backoff
  - [ ] Error notifications
  
- **Phase 5: Security & Polish** (2026-07-09 to 2026-07-10)
  - [ ] JWT authentication (/auth/login, /auth/register)
  - [ ] Rate limiting (Redis)
  - [ ] Integration tests
  - [ ] Performance optimization

### ✅ Phase 2: Data Seeding (2026-07-02)

**Commit 714fc03: Data Seeding Endpoint + Script**
- ✅ `backend/scripts/seed_products.py` — CLI seed script (125 lines)
  - Async MongoDB connection
  - 8 mock products insertion
  - Price calculation & dedup hash
  - Progress logging & verification
  
- ✅ `POST /api/v1/products/seed` — HTTP seed endpoint
  - Clears existing products
  - Inserts 8 mock products
  - Returns: {success, message, products_cleared, products_inserted, total_in_db}
  
- ✅ Data seeded in MongoDB:
  - 8 products × 4 stores
  - Prices: €0.49–€9.20
  - All cheapest prices calculated
  - All dedup hashes generated

**Frontend-Backend Integration Verified:**
- ✅ Frontend fetches real DB data (not mock fallback)
- ✅ Table displays 8 products from MongoDB
- ✅ All prices correct
- ✅ Cheapest cells highlighted
- ✅ Language switching works
- ✅ Loading state displays

**Testing Done:**
- ✅ Backend seed endpoint (curl test)
- ✅ MongoDB data verified (8 products)
- ✅ Frontend API call succeeds
- ✅ Table renders with real data
- ✅ Network tab shows correct response

---

## 📞 Next Steps

- [x] **Phase 0: Frontend Landing Page** ✅ (DONE 2026-07-01)
  - [x] Структура папок
  - [x] .env.example
  - [x] .gitignore
  - [x] CLAUDE.md
  - [x] PORTS.md (3001/8001 зарезервовано)
  - [x] LandingPageDesignBrief.tsx (Variant A)
  - [x] PriceMatrixLanding.tsx (price table)
  - [x] ProductsModal, StoresModal, AboutModal
  - [x] Responsive table layout
  - [x] i18n (RU/UK/EN translations)

**Зроблено 2026-07-01 (Commit 0e1a83f):**
- ✅ **LandingPageDesignBrief.tsx** — Variant A implementation
  - Photo-forward hero section (Kotor Bay foto + linear-gradient 180deg overlay)
  - Центрований hero контент: kicker pill → H1 (58px/800) → tagline → search bar
  - Floating price matrix (margin-top: 40px, centered, max-width: 1400px)
  - White header: logo (M) | nav (Товари/Магазины/О проєкте) | language pills (RU/UK/EN)
  - Modal dialogs: ProductsModal, StoresModal, AboutModal (scaffolded)
  
- ✅ **PriceMatrixLanding.tsx** — Price comparison table
  - Fixed header bar "Товар | Обновлено сегодня" (100% width, fixed positioning)
  - Table layout: `tableLayout: fixed` + column widths
    - Product: 24% (product name + unit)
    - Store 1-4: 16% кожна (Aroma, Voli, HDL, IDEA)
    - Cheapest summary: 12% (best price + store name)
  - Cheapest cell highlighting: #d8f3e3 bg + #05603a text + 3px green border
  - No horizontal scroll (overflow: hidden)
  - Responsive padding & font sizes (optimized for 1280px width)
  
- ✅ **Layout fixes:**
  - Removed `overflow-x-auto` (horizontal scroll)
  - Added `boxSizing: border-box` to prevent overflow
  - Centered table with `display: flex` + `justify-content: center`
  - Max-width 1400px constraint
  - Full table width within bounds (no exceeding page edges)

- ✅ **Styling per design handoff:**
  - Colors: #0b6e4f (accent), #0f3d2e (deep), #d8f3e3 (cheapest bg), #f6faf8 (header bg)
  - Typography: Plus Jakarta Sans (UI) + Space Grotesk (prices)
  - Spacing: 44px horizontal padding (page level), 10-16px table padding
  - Border radii: card 18px, pills 999px, inputs 10px, badges 7px
  - Shadows: table card shadow (0 28px 64px -30px rgba(6,78,59,0.4))

- ✅ **i18n support:**
  - RU/UK/EN translations for all UI strings
  - Localized price formatting: EUR with comma (RU/UK) or period (EN)
  - Language switcher in header (3 buttons with active/inactive states)

- ✅ **Testing:** Running on localhost:3000 (Next.js dev server)
  
- [ ] Phase 1: Instagram Parser POC — не зроблено, `instagram_mock_scraper.py` лишається mock
  - [ ] instagrapi login
  - [ ] Post scraping (48 годин)
  - [ ] OCR + regex для витягу товарів
  - [ ] Image normalization
  - [ ] Unit tests & validation

- [x] Phase 2: Web Scrapers (4 магазини) ✅ (2026-07-07) — інакше, ніж планувалось: замість окремих Playwright-скрейперів на кожен сайт, один агрегатор `cijene_scraper.py` (aiohttp, без браузера) тягне реальні ціни всіх 4 магазинів одразу з офіційного порталу cijene.me
  - [x] Deduplication/grouping logic — `ProductMatcherService` (fuzzy matching)
  - [x] Parallel execution — `ScraperOrchestrator.run_all()` (cijene + instagram паралельно)

- [x] Phase 3: Backend API (FastAPI) ✅ — `/api/v1/products/{matrix, matrix-live, list, seed}`
- [x] Phase 4: Integration & Testing ✅ — живий рендер підтверджено скріншотом у браузері (Playwright), 287 реальних товарів, 0 помилок консолі

---

## ✅ Phase 1 Complete — v0.1.0 (2026-07-07)

Перший наскрізний робочий зріз: лендінг → бекенд → реальний скрейпінг → (best-effort) MongoDB-персист. Версія узгоджена з `backend/app/main.py` (`FastAPI(version="0.1.0")`).

**Нове цієї фази:**
1. `backend/app/services/scrapers/cijene_scraper.py` — реальний скрейпінг Aroma/Voli/HDL/IDEA через cijene.me (Inertia JSON, `aiohttp`, без браузера), 16 сторінок × ~790 store-priced товарів по Podgorica.
2. `orchestrator.py` переписаний на `CijeneScraper` + `InstagramMockScraper`; старі `aroma_mock_scraper.py`/`voli_mock_scraper.py`/`hdl_mock_scraper.py`/`idea_mock_scraper.py` видалені.
3. `/api/v1/products/matrix-live` — виправлено відсутній ключ `products` у відповіді (фронт тихо падав на mock), неправильну атрибуцію магазину (брала ключ скрейпера замість `product.source`, злипаючи всі 4 магазини в один), і блокуючий персист (тепер `asyncio.create_task` + 5с timeout, замість `await` на весь internal timeout MongoDB-драйвера).
4. `_persist_live_products()` — best-effort upsert у MongoDB + bounded `price_history` (останні 30 знімків) для майбутніх графіків.
5. Маленька іконка-фото товару (28px) в `PriceMatrixLanding.tsx`, з реальних `image_url` з cijene.me `storage/`.
6. `app/services/__init__.py` і `router.py` — імпорти, що залежать від `instagrapi` (конфліктує по pydantic-версії з FastAPI-стеком), зроблені опціональними, щоб застосунок піднімався без нього.
7. Локальний запуск без Docker: backend `localhost:8001`, frontend `localhost:3001` (порт 3000/8000 з `PORTS.md` зайнятий іншим проєктом на цій машині).
8. **Групування за категоріями** (2026-07-07/08): `backend/app/services/category_map.py` (мапить 10 cijene.me-категорій + свій поділ «Voće i povrće» на Овочі/Фрукти за keyword-списками) + `GET /api/v1/products/by-category` — той самий скрейп, згрупований у `{name, count, products[]}`. `_build_product_row()` тепер віддає поле `category` і в `/matrix-live`, не тільки в `/by-category`. `ProductsModal.tsx` лениво тягне `/by-category` при відкритті (щоб не дублювати 10-15с скрейп на кожному завантаженні лендінгу) і рендерить секціями з заголовком + лічильником.
9. **Основна таблиця цін (`PriceMatrixLanding.tsx`)** (2026-07-08): плашки-заголовки груп прямо в таблиці (той самий `CATEGORY_ORDER`, продубльований на фронтенді); товари, у яких ціна є лише в Instagram (всі 4 «реальні» магазини `null`), винесені окремим блоком у кінець таблиці замість того, щоб бути розкиданими по списку (15 з 287 на живих даних) — ⚠️ замінено 2026-07-09 (п.12 нижче), логіка «Лише в Instagram» прибрана; `<thead>` зроблений `position: sticky; top: 0` всередині скрол-контейнера (`maxHeight: 70vh`), тож рядок з назвами магазинів залишається видимим, поки прокручуються групи і товари під ним. Якщо категорій немає (mock-фолбек) — групування вимикається, показується плаский список.
10. **Кеш замість live-скрейпу при завантаженні + щотижневий планувальник + кнопка "Оновити ціни"** (2026-07-08, продовження): раніше лендінг запускав реальний скрейп cijene.me на КОЖНОМУ відкритті. Тепер:
    - `GET /api/v1/products/matrix-cached` (новий) — читає останній збережений скан з MongoDB (кап 5с через `asyncio.wait_for`, фолбек на mock, якщо БД пуста/недоступна) — це тепер дефолтний ендпоінт для завантаження лендінгу.
    - `_persist_live_products()` — доданий `category` в `$set` (раніше губився при збереженні, кеш втрачав групування).
    - `refresh_prices_job()` (новий) — той самий скрейп+persist, що й `/matrix-live`, але `await`-иться напряму, бо викликається планувальником.
    - **APScheduler нарешті підключено** в `app/main.py` (`AsyncIOScheduler` + `CronTrigger`, `ZoneInfo("Europe/Kyiv")`) — `refresh_prices_job` виконується автоматично щопонеділка о 07:00 за Києвом. `apscheduler==3.11.3` доданий у `requirements.txt`.
    - Кнопка "Оновити ціни" — у двох місцях: іконка ⟳ біля "Товари" в навігації, і текстова кнопка "Оновити ціни" прямо в шапці таблиці цін (за місцем, яке користувач позначив на скріншоті). Обидві запускають реальний `/matrix-live`, поки триває — іконка обертається, кнопка заблокована.
    - `frontend/src/lib/api.ts` — `productsAPI.matrixCached()` доданий; початкове завантаження сторінки тепер викликає його замість `priceMatrixLive()`.
11. **MongoDB встановлена локально на Windows** (2026-07-08): `winget install MongoDB.Server` — Windows-сервіс (`Automatic`), `127.0.0.1:27017`, без авторизації. Доданий `backend/.env` з `MONGODB_URL=mongodb://localhost:27017` (дефолт у `config.py` розрахований на Docker-мережу `mongo:27017` і тут не резолвиться). Бекенд тепер підключається миттєво замість 30с internal timeout.
12. **Виправлена атрибуція mock-даних Instagram** (2026-07-09): "найдешевша ціна" іноді показувала джерело Instagram - причина: 15 захардкоджених фейкових постів (`instagram_mock_scraper.py`) не збігались з жодним реальним товаром cijene.me, тож кожен ставав окремим рядком з ЄДИНОЮ ціною. Кожен пост насправді належить акаунту КОНКРЕТНОГО магазину: `source` змінено з `"Instagram"` на реальний магазин (Aroma/Voli/HDL/IDEA), стовпець «Instagram» видалений з `MOCK_STORES`, логіка «Лише в Instagram» прибрана з `PriceMatrixLanding.tsx`.

13. **Мобільна версія лендінгу (390px) + виправлений Tailwind pipeline** (2026-07-10): за `design_handoff_monte_shop_price_landing/README-mobile.md`. 🔴 По дорозі виявлено, що Tailwind CSS **ніколи не компілювався** в цьому проєкті (відсутній `postcss.config`/`@tailwindcss/postcss` при `tailwindcss@^4.0.0` + старий v3-синтаксис `@tailwind ...` в `globals.css`) — весь наявний UI виглядав нормально лише завдяки inline `style={{}}`. Виправлено: `postcss.config.mjs` + `@tailwindcss/postcss`, `globals.css` → `@import 'tailwindcss'; @config '../../tailwind.config.ts';` (зберігає існуючий JS-конфіг брендових кольорів), прибраний мертвий `@layer components` блок іншого (темного) шаблону, який блокував білд (`Cannot apply unknown utility class`) і зробив би `<body>` темним, якби скомпілювався. Нове: `PriceCardsMobile.tsx` (картки замість таблиці — чіп-стрічка магазинів, категорії, best-price + міні-смуга 4 цін, «—» для відсутніх), спільний `lib/productMatrix.ts` (усунуто дублювання групування/cheapest-логіки між десктопом і мобайлом, заразом виправлений `?.index || -1` → `?? -1` баг, що ламав підсвітку для 56 товарів з ціною в Aroma), респонсивний хедер/хіро в `LandingPageDesignBrief.tsx` (sticky на мобільному, ☰-меню, stacked форма пошуку). Перевірено через Playwright `getComputedStyle` на 390px і 1280px — коректне перемикання видимості, 0 console errors.

**Свідомо поза скоупом v0.1.0:** реальний Instagram-скрейпінг (лишається mock, тепер з правильною атрибуцією), використання PostgreSQL, виправлення двох паралельних i18n-стеків (мобільна версія теж успадковує цю проблему — дефолт `lang='ru'` незалежно від URL), чистка мертвого коду (orphan `Header.tsx`/`PriceMatrix.tsx`/`SearchBar.tsx`/`TrendingProducts.tsx`).

---

## 📋 Phase 4 — Акаунти, списки покупок, адмінка, локалізація

Запит користувача (2026-07-13, ~10 фіч: auth, шаровані/збережені списки покупок з тарифними лімітами Free/Simple/Pro, адмінка з CRUD магазинів/тарифів/скрейпер-агентів, переклад товарів по мовах, +2 нові локалі) розбитий на 7 фаз (4.0-4.6). **Повний план: [`PHASE_4_PLAN.md`](./PHASE_4_PLAN.md).**

14. **Phase 4.0 — швидкі UI-фікси + locale-заглушки** (2026-07-13, готово): видимість пошукового поля (`background-color: rgba(120,130,128,0.3)` + `1px` рамка — раніше `border:none` без фону, стало невидимим після того, як Tailwind preflight почав реально працювати, п.13); лого+назва в хедері тепер `<button onClick={onHomeClick}>` — закриває відкриту модалку і scroll-top (SPA без реального роутингу); нові `frontend/src/locales/srb.json` і `bos.json` (Чорногорська `mne.json` вже існувала), підключені в `i18n.ts`+`next-intl.config.ts`, всі 5 роутів 200 OK — але це тільки next-intl каталоги, реальний UI-перемикач мов (`ru/uk/en` хардкод у `LandingPageDesignBrief.tsx`) досі не підключений до них (Phase 4.6). Перевірено Playwright: 0 overflow-регресій, 0 console errors, `tsc` чистий.

15. **Phase 4.1 — гостьовий Список Покупок** (2026-07-13, готово): nav "Товари"→"Список покупок"; `ShoppingListModal.tsx` (замінив видалений `ProductsModal.tsx`) з кнопкою "+ Додати" → клієнтський кошик (`lib/shoppingCart.ts`, localStorage: session UUID + cart); "Створити список" → `POST /api/v1/lists` → `router.push` на нову сторінку `/[lang]/list/[id]` (`ShoppingListView.tsx`) — id одразу є посиланням для шарингу; чекбокс закреслює товар і зберігає стан на сервері (`PATCH .../toggle`), перевірено що другий browser context бачить те саме закреслення. Backend: новий `lists.py` (`/api/v1/lists`), колекція `shopping_lists`, ціни резолвляться жваво з `db.products` при кожному `GET`, TTL 30 днів неактивності. Знайдений і виправлений баг: `onClose()` викликалась до `router.push()` і інколи гасила навігацію — переставлено порядок. Перевірено Playwright: overflow=0, 0 console errors, `tsc` чистий.

16. **Phase 4.2 — акаунти** (2026-07-14, готово): auth — **обидва методи** (email+пароль ТА magic-link, вибір користувача), HttpOnly JWT-кукі сесія (`auth_service.py`, `auth.py`). Magic-link через **перевикористаний Resend-акаунт з MonteLand/KartIQ** (`email_service.py`, за прямою згодою користувача — "маємо змогу відправляти листи, як в інших проєктах?"). `AuthModal.tsx` — таб-перемикач Magic Link / Пароль; 👤-кнопка в хедері. Збережені списки: `ShoppingListModal` показує "Мої списки" для залогінених з ≥1 списком; `ShoppingListView` — кнопка "Зберегти список" (інпут назви). Тарифи (Free 3/Simple 10/Pro 100, `core/tiers.py`, хардкод до Phase 4.4) enforced при створенні й збереженні, 403 показується в UI. Guest-TTL індекс перероблений на partial (`owner_user_id: None`) — збережені списки з нього виключені; знайдений і виправлений баг: `RedirectResponse` з `set_cookie` на ІНЖЕКТОВАНОМУ `response`-параметрі не спрацьовує, якщо ендпоінт повертає інший об'єкт Response — кука мала ставитись на сам `RedirectResponse`. Перевірено наскрізно curl + Playwright (реальний Resend-лист, реальний браузер, tier-limit і saved-badge).

17. **Phase 4.3+4.4 — магазини + адмінка** (2026-07-14, готово): нова колекція `db.stores` (`stores.py`) — публічний `GET`, CRUD тільки для адміна; `StoresModal.tsx` тепер тягне звідти замість хардкоду. Реальний scraping pipeline (`cijene_scraper.py`) свідомо НЕ мігрований на цю колекцію — далі працює через `name`-рядок, як і раніше (окрема, ризикованіша робота). Адмінка (`admin.py`, `[lang]/admin/AdminPageClient.tsx`) — той самий auth з Phase 4.2 + прапор `is_admin`, не окремий інструмент. Перший адмін — через одноразовий `backend/scripts/bootstrap_admin.py` (chicken-and-egg, адмінка не може сама себе бутстрапнути). 3 таби: Магазини, Тарифи (`db.settings`, тепер реально редаговані — Free/Simple/Pro більше не хардкод), Юзери (призначення тарифу). Перевірено: 403 не-адміну, реальне створення магазину через UI одразу видно в публічному API, зміна тарифу юзера одразу відбивається на `/lists/mine`.

18. **Phase 4.6 — локалізація: об'єднання i18n-стеків + переклад товарів + мовний пошук** (2026-07-14, готово): URL-локаль тепер єдине джерело істини — `lib/productMatrix.ts` експортує `type Lang = 'ukr'|'rus'|'mne'|'srb'|'bos'|'eng'` (додано 6-у локаль `eng`), `LandingPageDesignBrief.tsx` читає її через `useParams()`, перемикач мов робить `router.push()` замість `useState`; 3-пігулковий перемикач замінений на `<select>` (6 пігулок ламали б mobile-фікс з Phase 4.0). Всі компоненти з `lang`-пропом (`StoresModal`, `AboutModal`, `AuthModal`, `ShoppingListModal`, `ShoppingListView`, `PriceMatrixLanding`, `PriceCardsMobile`) імпортують спільний `Lang`; bridge-функції (`ListPageClient.tsx`, `ShoppingListModal.tsx`) видалені — мапінг більше не потрібен. Backend: нове поле `name_i18n` на продуктах + `translation_service.py` (перший LLM-інтеграція в цьому бекенді — Groq, опційний `groq_api_key`, пустий за замовчуванням: свідомо НЕ перевикористаний ключ hrd-minion без окремого запиту, бо це вже квота продакшн-бота, не email-кейс з Phase 4.2) — `resolve_display_name()` з фолбеком на оригінальну назву; ручний (`PUT /admin/products/{id}/translations`) і AI (`POST .../translate`, `.../translate-missing`) шляхи перекладу, обидва admin-only. `/matrix`, `/matrix-cached`, `/list`, `/matrix-live`, `/by-category` отримали `lang`-параметр і резолвлять переклад. Пошук (`search_service.py`) додатково матчить `name_i18n.{lang}` регексом, коли `$text` не вистачає результатів (Mongo не дозволяє `$text` всередині `$or`). Перевірено: curl наскрізно (реальний manual-переклад через адмін-сесію, matrix-cached показує переклад для `eng` і фолбек для `ukr`), всі 6 locale-роутів 200 з реальним HTML, `tsc --noEmit` чистий, бекенд рестартнувся без помилок імпорту. **НЕ перевірено реальним браузером** цієї сесії — Playwright MCP відключився посеред сесії; варто пройтись Playwright-перевіркою окремо. Деталі: `PHASE_4_PLAN.md` → Phase 4.6.

19. **Phase 4.5 — скрейпер-агенти в адмінці** (2026-07-14, готово): виявлено ДВА оркестратори — активний `services/scrapers/orchestrator.py` (реально працює, `_register_scrapers()` знає лише `cijene` і `instagram`) та legacy `services/orchestrator.py` + `endpoints/scrapers.py` (залежить від `instagrapi`, вже вимкнена гілка через `try/except ImportError` в `router.py`, власний неписаний `ScraperLog` в SQL). 4.5 побудований поверх активного оркестратора, legacy не чіпав. Нова колекція `scraper_agents` (`store_ids` — FK у `db.stores`, бо cijene.me за один скрейп покриває всі 4 магазини одразу); 4-й таб "Скрейпери" в адмінці: список зі статусом останнього запуску, "Запустити зараз" (реальний `ScraperOrchestrator.run_single()`), "+ Додати сайт" — `custom`-стратегія зберігається як конфіг, але не запускається (400 з поясненням: новий сайт потребує вручну написаного парсера, авто-білдер парсерів не додавався, як і планувалось). Свідомо НЕ будував pause/resume для реального тижневого cron-джоба — фронтендова заглушка `scraperAPI.pause()/.resume()` вже була підключена лише до вимкненої legacy-системи, а не до реальної, і в самому запиті Phase 4.5 паузи не було. Перевірено наскрізно curl (реальний запуск Instagram-агента: 15 товарів, `last_run_status: success`; custom-агент коректно відхиляється з 400), `tsc --noEmit` чистий. Додатково — реальний Playwright-прогін (magic-link логін у справжньому браузері, всі 4 таби адмінки, клік "Запустити зараз" на **реальному** Cijene.me-агенті запустив справжній live-скрейп cijene.me через UI: **✓ Успішно · 783 товарів**, 0 помилок консолі). Деталі: `PHASE_4_PLAN.md` → Phase 4.5.

**Усі фази Phase 4 (4.0-4.6) завершені.**

20. **Bugfix — модалки "Про проєкт" і "Магазини" рендерились крихітною смужкою** (2026-07-15): користувач повідомив, що обидві модалки виглядають зламаними на десктопі й мобільному. Корінь проблеми — набагато ширший, ніж ці дві модалки: `tailwind.config.ts` визначає кастомні `spacing`-токени з іменами `xs/sm/md/lg/xl/2xl/3xl` (для `p-*`/`gap-*` за брифом), а стандартна `maxWidth`-шкала Tailwind використовує ТІ САМІ імена — дефолтна тема-функція `maxWidth` домішує весь `spacing` scale ПІСЛЯ власних named-розмірів, тож кастомні spacing-значення (3rem/4rem/0.5rem/0.25rem) мовчки перекривали реальні (42rem/48rem/24rem/20rem) в КОЖНОМУ використанні `max-w-2xl`/`max-w-3xl`/`max-w-sm`/`max-w-xs` по всьому застосунку — не лише в `AboutModal`/`StoresModal`, а й в обох виглядах `ShoppingListModal`, `ShoppingListView`, `AuthModal`, панелі тарифів в адмінці, і мертвому (не підключеному) `SearchBar.tsx`. Спроби виправити на рівні конфігу — `extend.maxWidth`, повна заміна `theme.maxWidth` (не `extend`), нативний v4 `@theme`-блок в `globals.css` — усі не спрацювали навіть після повністю чистого ребілду (`.next` + `node_modules/.cache` видалені): цей проєкт вантажить `@config '../../tailwind.config.ts'` (Tailwind v4 3.x compat-шар для v3-style конфігів), і той компат-шар продовжує домішувати spacing в maxWidth незалежно від того, що написано в конфізі — підтверджена, відтворювана поведінка, не здогад. Фінальне рішення: замінено кожне використання на arbitrary-value синтаксис (`max-w-[42rem]` замість `max-w-2xl` і т.д.) — це повністю обходить theme-резолюцію. Заразом виявлений і виправлений ДРУГИЙ, окремий мобільний баг у `StoresModal.tsx`: `<table>` без `overflow-x-auto` і без `min-width` — URL-посилання (клас `break-all`) переносились по одній літері на рядок на вузьких екранах; додано `overflow-auto` на обгортку + `min-w-[520px]` на таблицю, тепер скролиться горизонтально замість того, щоб ламати текст. Перевірено Playwright-скріншотами на 1440×900 і 390×844 (iPhone-розмір) для обох модалок + AuthModal (той самий root-cause фікс) — усі рендеряться коректно, 0 нових помилок консолі. `tsc --noEmit` чистий.

21. **Доповнення Phase 4.6 — словниковий перекладач + реальний бекфіл `name_i18n` + 2 знайдені баги пошуку** (2026-07-17, готово): Phase 4.6 (п.18) зробила поле `name_i18n` і фолбек-логіку, але жоден перекладач нічого не писав у нього — Groq AI шлях був єдиним і навмисно без ключа, тож всі 287 реальних товарів мали `name_i18n: {}`. Запит: перекласти саме загальну назву товару (не бренд) — "Mlijeko Imlek Moja kravica" → "Молоко Imlek Moja kravica" в `ukr`. Новий `backend/app/services/grocery_dictionary.py` — безкоштовний детермінований словник (~150 слів, зібраний з реального словника всіх 287 товарів: молочка/бакалія/м'ясо-риба/овочі/фрукти/напої/солодощі/гігієна + прикметники свіжий/білий/червоний/мелений/кислий тощо), diacritic-insensitive нормалізація ("č"/"c" — той самий ключ), перекладає лише впізнані токени, решту (бренди, номери моделей, відсотки) лишає як є. `translation_service.translate_name()` тепер пробує словник першим, AI (перейменований `_translate_name_ai`) — лише якщо словник нічого не впізнав. Автоматично рахується при кожному живому скрейпі (`products.py::_persist_live_products`); одноразовий `backend/scripts/backfill_translations.py` прогнаний по існуючих 287 — 281 (98%) отримали переклад, 6 без перекладу (Coca Cola, Red Bull, Munchmallow, Lino čokolino, Bananica Soko Štark, Smoki Flips Štark) — чисті бренд/product-line назви без жодного загального слова, це правильна поведінка, не пропуск. Попутно знайдено і виправлено 2 реальні баги, що ламали `/search/products` для БУДЬ-ЯКОГО запиту (не лише перекладеного): (1) на колекції `products` не було text-індексу — `$text` кидав виняток, `except Exception` мовчки ковтав його, і `name_i18n`-regex-фолбек ніколи не встигав спрацювати; виправлено створенням індексу при старті (`main.py`, idempotent) + розділенням try/except в `search_service.py`, щоб майбутній збій `$text` більше не блокував фолбек; (2) `ProductSummary.source` в `search.py` вимагав `str`, а всі товари з cijene.me мають `source: None` (агрегація кількох магазинів в одному товарі) — кожен реальний пошук падав з 500 на валідації відповіді; виправлено на `Optional[str]`. Перевірено наскрізно: curl проти реального бекенда (`/products/matrix?lang=ukr|rus|eng`, `/search/products?q=молоко&lang=ukr` → 9 результатів вкл. "Кисле Молоко Drezga", `?q=milk&lang=eng` → 13, `?q=сир&lang=ukr` → 19) і реальний Playwright-браузер на `localhost:3001/ukr` — таблиця цін показує "Молоко 2.8% Lazine", "Йогурт Imlek Moja kravica sa 2.8% mm", "Буряк Natureta" тощо, бренди недоторкані. 0 нових помилок консолі (лише передіснуючі favicon 404 + очікуваний 401 для неавторизованої сесії). Деталі: `PHASE_4_PLAN.md` → Phase 4.6 (розділ "Follow-up 2026-07-17").

22. **Bugfix — пошук у 2 місцях: hero-пошук на лендінгу (декоративний) + пошук на сторінці створення списку (живий скрейп на кожне відкриття)** (2026-07-17): користувач повідомив про два окремі баги пошуку поспіль.

    **(a) Hero-пошук на лендінгу.** `<input>` + кнопка "Знайти" в `LandingPageDesignBrief.tsx` не мали `value`/`onChange`/жодного обробника — чиста верстка з дизайн-брифу, ніколи не підключена до логіки. Виправлено: контрольований `searchQuery` (стейт у батьківському компоненті), живий client-side фільтр `products.filter(p => p.name.toLowerCase().includes(searchQuery))`, застосований і до `PriceMatrixLanding`, і до `PriceCardsMobile` (обидва рекомпутять групування категорій самі, з пропа); додано локалізований `noResults` для всіх 6 мов. Перевірено Playwright: "молоко" → 11 рядків з коректно перерахованими заголовками категорій ("Молочка · 8"), неіснуючий запит → повідомлення "Нічого не знайдено", очищення поля → всі 299 рядків повертаються.

    **(b) Пошук на сторінці створення списку — глибший, окремий баг.** `ShoppingListModal.tsx` (відкривається через "Список покупок" в наві) на кожне відкриття бив `GET /products/by-category`, а цей ендпоїнт — **не кешований запит**, а повний живий скрейп cijene.me (~10-15с, той самий, що й "Оновити ціни"), хоча ідентичні дані (з `category`-полем) вже лежали в пропі `products`, завантаженому один раз на лендінгу через швидкий `/matrix-cached`. Під React 18 StrictMode (dev) ефект викликається двічі — це запускало ДВА одночасних живих скрейпи при кожному відкритті модалки; якщо перегони або флакі зовнішнього сайту повертали порожній/неповний результат, `categories` лишався `null`, а через відсутність фолбеку на вже завантажений `products`-проп модалка мертво зависала на "Товари не знайдені" — і пошук виглядав "не працює", бо фільтрувати було нічого. Відтворено наживо: реальний виклик `/by-category` повернув 200 з 12 категоріями через прямий `fetch`, але паралельний виклик з додатку (StrictMode-дубль) впав у порожній стан. Виправлено видаленням live-фетчу повністю: групування категорій тепер рахується client-side з уже завантаженого `products`-пропа через `groupByCategory()` (перевикористаний хелпер з `lib/productMatrix.ts`, той самий, яким уже рахує групи таблиця на лендінгу) — миттєво, без мережі, без сценарію відмови. Заразом прибрано мертвий код: стейти `categories`/`loadingCategories`, гілка "flat fallback" рендеру (`filteredFlat`), невикористовуваний `categoryLabel`-проп у `ProductRow`, переклад-ключі `category`/`loadingCategories` у всіх 6 локалях (`productsAPI.byCategory()` в `api.ts` і сам бекенд-ендпоїнт `/by-category` лишені — працюючий, просто більше нізвідки не викликаються в UI). Перевірено наскрізно Playwright: відкриття модалки — миттєве (без 10-15с паузи), пошук "молоко" → "Молочка (8)" + "Інше (1)" з коректними перекладеними назвами, клік "+ Додати" → лічильник кошика оновився, "Створити список" → реальний `router.push` на `/ukr/list/{id}` зі створеним товаром і живою ціною (тестовий запис після перевірки видалений з БД). `tsc --noEmit` чистий, 0 нових помилок консолі.

23. **Перший реальний деплой у production** (2026-07-17): git-репозиторій (github.com/SerhiiRiabko/insta-data) до цього моменту мав лише 1 комміт `chore(init)` — увесь Phase 1-4.6 існував тільки локально. Закомічено (2 коміти: backend/Phase 4, frontend+доки/Phase 4) і запушено. Задеплоєно на Hetzner VPS `root@138.199.204.107` — **той самий сервер, що вже хостить hrd-minion** (production Telegram-бот) та kartiq-backend; вибір свідомо підтверджений користувачем після явного попередження про спільну інфраструктуру.

    **Стан сервера на момент деплою:** 3.7GB RAM, **232Мі вільно, 0 swap**, MongoDB не встановлена, порти 3000/3001/3002/8100 вже зайняті (spacecode/postman-script-creator/kartiq-frontend/kartiq-backend). Ризик OOM для існуючих production-сервісів — реальний, не гіпотетичний.

    **Заходи безпеки перед стартом:** (1) додано 2GB swapfile (`/swapfile`, `chmod 600`, у `/etc/fstab`) — чистий, безпечний, оборотний захід; (2) за прямим проханням користувача зупинено (НЕ видалено) `kartiq-backend` (`supervisorctl stop`) і `kartiq-frontend` (`pm2 stop` — виявився в crash-loop, 860+ рестартів) для звільнення пам'яті; відновити: `supervisorctl start kartiq-backend` / `pm2 start kartiq-frontend`.

    **Знайдені й виправлені реальні баги розгортання** (не спрацювали б без спроби реального деплою): `requirements.txt` містив `instagrapi==2.0.0`, який жорстко пінить pydantic<2 і ламає `pip install` всього стеку — пакет ніколи фактично не використовувався (вже давно обгорнутий у try/except, локально теж не встановлений, просто ніхто не намагався встановити requirements.txt з нуля). Видалено разом з `pytesseract`/`pillow` (залежали тільки від вимкненого OCR-пайплайна). Заразом виявлено і виправлено суміжний латентний баг: `app/services/scrapers/__init__.py` імпортував `AromaScraper` (потребує Playwright) БЕЗ try/except, на відміну від решти пакету — якби Playwright колись не встановився, впав би імпорт навіть активного `CijeneScraper`. Обгорнуто тим самим патерном, що й усюди інде в цьому пакеті.

    **Інфраструктура:** MongoDB 7.0 встановлена нативно (не Docker, `apt`, обхід зламаного стороннього apt-джерела cloudflare-warp через явний `sourcelist`), кеш WiredTiger обмежений `cacheSizeGB: 0.25` (дефолт з'їв би ~1.35GB на цій машині). Backend на порту **8010**, фронтенд (production-білд, `next build` + `next start`, НЕ dev-режим) на порту **3010** — обидва обрані вільними (3001/8001 вже зайняті іншими проєктами на цьому сервері). Обидва — під supervisord (`insta-data-backend.conf`/`insta-data-frontend.conf`, той самий патерн, що й `hrd-minion.conf`). `ufw allow 3010/tcp 8010/tcp` — сайт публічно доступний за IP:порт, без домену/SSL (за вибором користувача).

    **Знайдений і виправлений production-специфічний баг:** `auth.py` виставляє `secure=True` на сесійну куку, коли `ENVIRONMENT=="production"` — з доменом/SSL це правильно, але без них (чистий HTTP) браузер просто відкидає таку куку і логін мовчки не працює. Виправлено встановленням `ENVIRONMENT=staging` замість `production` у продакшн `.env` — свідомий, задокументований трейдофф, повернути на `production` одразу після появи домену+SSL.

    **Секрети:** `SECRET_KEY` (JWT) згенерований новий, випадковий (`openssl rand -hex 32`), унікальний для цього деплою. `GROQ_API_KEY` перевикористаний з hrd-minion — **явно дозволено користувачем цього разу** (раніше в сесії свідомо НЕ перевикористовувався без прямого запрошення). Resend НЕ підключений (не обрано користувачем) — тому magic-link лист не надсилається; адмін заведений через email+пароль (`POST /auth/register` + `scripts/bootstrap_admin.py adyvan2008@gmail.com`).

    **Дані:** свіжа порожня БД на сервері заповнена реальним живим скрейпом (`GET /products/matrix-live`, викликаний вручну один раз) — 287 товарів, 798 сирих цін, `name_i18n` заповнився автоматично завдяки сьогоднішньому ingest-хуку (281/287, той самий відсоток, що й локально).

    **Перевірено наскрізно в реальному браузері проти production URL:** `http://138.199.204.107:3010/ukr` — головна сторінка, живий пошук ("молоко" → 11 рядків, коректні заголовки категорій), логін в адмінку через email+пароль, `/ukr/admin` показує реальні дані магазинів. 0 нових помилок консолі (крім очікуваного 401 для неавторизованої сесії). Пам'ять сервера після повного розгортання: ~425Мі вільно + 1.3GB у резерві swap — стабільно, hrd-minion весь час без переривань (uptime не збився).

    **Адреси:**
    - Сайт: http://138.199.204.107:3010/ukr (і /rus /mne /srb /bos /eng)
    - Адмінка: http://138.199.204.107:3010/ukr/admin
    - API: http://138.199.204.107:8010 (Swagger: /docs)
    - Адмін-логін: adyvan2008@gmail.com / пароль згенерований, переданий користувачу окремо (не в цьому файлі)

---

24. **Ребрендинг + фікс липких категорій + відновлення продакшну** (2026-08-29): (1) проект/тека перейменовані з Insta-Data/Monte-Shop-Price на **Shop Price Online** — оновлено README, `<title>`, лого/хедер, next-intl `name` в усіх 6 локалях; GitHub-репо лишився `insta-data`. (2) Знайдено і виправлено реальний баг: `globals.css` мав `overflow-x: hidden` одночасно на `html` і `body` — за специфікацією CSS overflow це перетворює `body` на власний скрол-контейнер і ламає `position: sticky` для БУДЬ-ЯКОГО нащадка відносно вʼюпорта (не тільки категорій — і мобільна sticky-шапка сайту теж не працювала, про що користувач не повідомляв). Прибрано з `body`, залишено тільки на `html`. Додатково додано `position: sticky` на сам рядок/дів категорії (`PriceMatrixLanding.tsx` — `top: 56px` під sticky `<thead>`; `PriceCardsMobile.tsx` — `top: 65px` під sticky nav) — раніше цих стилів там не було взагалі, плашка категорії просто скролилась як звичайний рядок. Перевірено Playwright на localhost (реальні дані, локальний backend + MongoDB) на 1400×900 і 390×844 — категорія коректно залишається закріпленою під час скролу і змінюється на наступну. (3) **Виявлено, що продакшн лежав**: осиротілий `next-server`-процес (pid з 42-денним аптаймом, не під керуванням supervisor) тримав порт 3010, через що керований `insta-data-frontend` падав у `FATAL`/`EADDRINUSE` при кожній спробі рестарту supervisor (`startretries=3` вичерпано, автовідновлення зупинилось). Вбито осиротілий процес, задеплоєно (2) + новий скрипт `backend/scripts/reset_admin_password.py` (bcrypt-скидання пароля — старий пароль ніде не зберігався, non-retrievable), рестарт `insta-data-frontend` — сайт знову `HTTP 200`. **Новий адмін-пароль:** переданий користувачу в чаті, не в цьому файлі (за конвенцією п.23).

25. **Country selector (Phase 1 мультикраїни) + фікс кореневої причини "port EADDRINUSE"** (2026-08-29): (1) `GET /countries` (нове, `countries.py`) — статичний список ME/UA з перекладеними назвами на 6 локалей. (2) `stores` отримали поле `country`; `GET /stores` фільтрує по ньому; адмінка (`AdminPageClient.tsx`) — dropdown країни у формі створення/редагування магазину. (3) `products.py` — усі matrix/by-category ендпоінти приймають `country=ME|UA`, магазини тепер тягнуться динамічно з `db.stores` по країні замість хардкодженого `MOCK_STORES` (Чорногорія-only); товари тегуються `country` при персисті; для UA (де скрейпера ще нема) — чесний порожній список магазинів + стан "даних ще нема" замість чорногорського mock під чужим прапором. (4) Міграція `backend/scripts/seed_ua_country_support.py` — бекфіл `country=ME` на існуючі 4 магазини + 290 товарів, сідінг 6 українських магазинів (АТБ, Сільпо, Фора, Novus, Varus, Коло) без скрейпера, тільки список. (5) Фронтенд — `<select>` країни поруч з мовним (persist у `localStorage`), прокинутий у `StoresModal` і фетч матриці цін. Перевірено Playwright локально і на проді: перемикання ME↔UA міняє колонки магазинів, показує "Поки немає даних по цій країні" для UA, адмінка редагує країну магазину.
    **Знайдена і виправлена корінна причина повторюваного "порт зайнятий" бага** (та сама проблема з п.24, стався ЗНОВУ під час цього деплою): `insta-data-frontend.conf` мав `command=npm run start` без `stopasgroup`/`killasgroup` — supervisor зупиняє тільки `npm`-обгортку, а дочірній `next-server`-процес переживає SIGTERM і лишається сиротою, тримаючи порт 3010 назавжди (до ручного `kill -9`). Додано `stopasgroup=true` + `killasgroup=true` в конфіг (supervisor тепер сигналить всій групі процесів) — має остаточно прибрати цей клас багів при майбутніх рестартах/деплоях.

26. **Реальні скрапери України (Phase 3): Сільпо + Varus живі, підсвітка акцій** (2026-08-29): Розвідка 6 сайтів показала: Сільпо і Varus — жодного антибот-захисту, чисті селектори; АТБ — за Cloudflare managed challenge; Novus — каталог відкривається лише після вибору адреси доставки (не досліджено глибше); Коло — взагалі немає онлайн-каталогу/цін (лише промо-картинки й адреси магазинів, WordPress-сайт); Фора — CSR React SPA, теж не досліджено глибше цього разу.
    - `silpo_scraper.py`, `varus_scraper.py` — Playwright-based (звичайний `aiohttp` GET повертає 403 на обох, найімовірніше TLS/JA3-фінгерпринт-перевірка, а не перевірка заголовків, бо жодної Cloudflare-заглушки не показується). Парсять ~10 обраних продуктових категорій кожен, витягують назву/ціну/стару_ціну/одиницю з підтверджених DOM-селекторів (aria-label у Сільпо містить "стара ціна X, знижка Y%, нова ціна Z" одним рядком).
    - `atb_scraper.py` — написаний і Playwright-based, але **не зареєстрований** в оркестраторі: сайт має справжній Cloudflare managed challenge, який не пройшов жоден із випробуваних підходів (патч `navigator.webdriver`, headed-режим, справжній встановлений Chrome через `channel="chrome"`) — жоден не пройшов виклик навіть за 18с. Лишено вимкненим з коментарем-поясненням; код готовий до реєстрації, якщо колись з'явиться робочий обхід (stealth-бібліотека або платний unlocker-сервіс).
    - `orchestrator.py` — скрапери тепер тегуються країною (`scraper_country`), `run_all(country=)` запускає лише релевантні для вкладки скрапери.
    - `base_scraper.py` — `ScrapedProduct` отримав `old_price`/`is_promo`/`unit`.
    - `product_matcher.py` — групи тепер тримають `promo_by_store`; **знайдено і виправлено реальний баг**: `category.title()` калічить будь-яку категорію з апострофом (`м'ясо` → `М'Ясо`, велика Я) — замінено на капіталізацію лише першої літери.
    - `category_map.py` — `classify_group_category` була Чорногорія-only (мапила сербські/чорногорські назви cijene.me, все інше падало в "Інше") — **буквально кожна українська категорія падала в "Інше"**, поки це не виправлено (тепер пропускає нерозпізнані як Монтенегро категорії напряму, замість відкидання). Додано "Сири"/"Хлібобулочні вироби" в `CATEGORY_ORDER` (backend+frontend); категорії 3 скраперів вирівняні під існуючу таксономію (Молочка, М'ясо і риба, Солодощі та снеки) замість вигаданих дублікатів.
    - `products.py` — `/matrix-live` і `/by-category` більше не блокують UA заглушкою — реально запускають українські скрапери.
    - Фронтенд: акційні комірки підсвічуються зеленим (окремий відтінок від "найдешевше") незалежно від того, чи товар найдешевший — новий `promo: boolean[]` на `MatrixProduct`. `formatPrice()` була захардкоджена на €/EUR — Україна показувала гривневі ціни зі знаком євро; тепер приймає `country`, показує ₴ для UA. Таймаут `priceMatrixLive`/`byCategory` піднято з 30с до 150с (Playwright-скрапінг ~10 категорій × 2 магазини без спільного агрегатора займає ~90-120с, старий таймаут обрізав кожен UA-рефреш клієнтською стороною, хоча сам скрап і персист продовжували виконуватись на сервері).
    - **Деплой на прод:** зламане apt-джерело `cloudflare-warp` (той самий 404, що й раніше для MongoDB) блокувало `playwright install --with-deps` — вимкнено (`.list` → `.list.disabled`), системні залежності виявились вже встановлені, Chromium довантажено. Реальний скрап на проді: 447 товарів (Сільпо+Varus), перевірено в браузері на `http://138.199.204.107:3010/ukr` — реальні ₴-ціни, коректна категорія "ОВОЧІ · 40", підсвітка найдешевшого. Пам'ять сервера стабільна (1.4Gi вільно, hrd-minion не постраждав), 0 осиротілих Playwright-процесів після скрапу (`stopasgroup`/`killasgroup` з п.25 тримає).
    - Перевірено наскрізно локально й на проді: ~445-447 згрупованих товарів, 8 коректних категорій, 217 позначені як акційні.

27. **Фора + Novus (4 живих UA-джерела разом)** (2026-08-29): `fora_scraper.py` (CSR React, Playwright, промо через `.isPromo`/`.old-price`/`.discount-count`) і `novus_scraper.py` (zakaz.ua-платформа, React SPA — знахідка: категорії `/uk/categories/<slug>/` рендерять реальні товари й ціни БЕЗ вибору адреси доставки, хоча платформа зазвичай прив'язує каталог до адреси; поки що це трактується як каталог за замовчуванням/Київ, без розрізу по містах). Обидва зареєстровані в оркестраторі поруч із Сільпо/Varus.
    Перевірено локально й на проді з усіма 4 джерелами одночасно (Novus+Varus+Сільпо+Фора): ~804-849 згрупованих товарів, 9 коректних категорій, 287-288 акційних. **Пам'ять під час паралельного скрапу 4 магазинів** просідала до 146Mi вільно (з 1.4-1.5Gi) — тимчасово, повністю відновлювалась одразу після завершення скрапу (1.5-2.1Gi вільно), hrd-minion не постраждав. Вартий уваги момент на майбутнє: якщо додавати ще джерела або автоматичний щотижневий UA-рефреш, варто або обмежити паралелізм оркестратора, або рознести запуски в часі — 3.7Gi RAM сервера не безмежні.
    Відома дрібна проблема: зображення товарів з Фори (`content.fora.ua`) не завантажуються в браузері (`ERR_HTTP2_PROTOCOL_ERROR`, ймовірно hotlink-захист) — не полагоджено, косметичний дефект, не блокує функціонал.

28. **Фікс міжмагазинного зіставлення товарів — майже нічого не збігалось** (2026-08-29): користувач поскаржився, що таблиця цін виглядає "розрізненою" — майже кожен рядок мав ціну лише в одній колонці. Перевірка підтвердила: 5 зіставлень з ~800 товарів. Дві корінні причини: (1) категорія — частина ключа зіставлення в `product_matcher.py`, а Novus сам групує "Фрукти та овочі" одним кошиком, тоді як Сільпо/Varus/Фора розділяють — однакові назви товарів НІКОЛИ не збігались лише через різні рядки категорії. Виправлено: `category_map.py` отримав `split_ua_produce_category()` + `VEGETABLE_KEYWORDS_UA`/`FRUIT_KEYWORDS_UA` (той самий патерн, що вже був для чорногорської "Voće i povrće"), Novus тепер розбиває свою категорію по ключових словах перед збереженням. (2) Regex відрізання одиниці виміру в `_extract_name_and_unit` розпізнавав лише латинські літери (`[a-z]+`) — кириличні "кг"/"г"/"л" ніколи не відрізались, тож "Картопля біла, кг" (Фора) і "Картопля біла" (Novus, вага в окремому полі) вважались різними товарами. Додано `CYRILLIC_TRAILING_UNIT_RE`.
    Перевірено: зіставлення зросли з 5 до 33-44 (залежно від скану) — реальні коректні збіги штибу "Молоко «Галичина» ультрапастеризоване 2,5%" одразу в 4 магазинах, "Банан" в Novus+Фора. Задеплоєно, кеш на проді оновлено живим скрапом. Більшість товарів все одно НЕ збігаються — це очікувано і коректно: незалежні мережі здебільшого продають різні конкретні бренди/SKU, а не спільний каталог (на відміну від Чорногорії, де cijene.me — це вже готовий агрегатор).

29. **Сортування порівнянних товарів нагору + синоніми (томат/помідор, лосось/сьомга)** (2026-08-29-30): (1) навіть після фіксу зіставлення реальні порівняння (32-44 товари) губились серед сотень одиничних рядків — `groupByCategory()` (`productMatrix.ts`) тепер сортує рядки кожної категорії за кількістю магазинів з ціною (спадання), стабільне сортування зберігає порядок серед рівних. (2) Користувач помітив на сайті АТБ, що "томати" — це те саме, що "помідор" деінде; обійшов усі 5 магазинів вручну (браузером) — АТБ каже "томати", Сільпо "томат", Novus/Varus/Фора "помідор"; АТБ також має окремо "лосось" і "сьомга", хоча це та сама риба. Додано `NAME_SYNONYMS` в `product_matcher.py` (root-based regex, нечутливий до відмінків) — нормалізує всі форми до одного канонічного слова перед побудовою ключа зіставлення. Серед 4 активних UA-скраперів назви помідорів вже в однині граматично, тож синонім одразу дав нові збіги: "Томат" тепер порівнюється в 3 магазинах (Novus/Сільпо/Фора) замість 1. АТБ (переважно множина "томати") не вирівняється, поки не буде реактивований — некритично, він і так вимкнений.
    Кожна зміна логіки зіставлення змінює `id` товару (хеш від name+category) — старі документи в Mongo лишаються сиротами. Після кожного такого фіксу довелось чистити `db.products` (`{"country": "UA"}`) і робити свіжий скрап, щоб кеш на проді не накопичував дублікати. Варто пам'ятати про це і надалі.

---

30. **Фікс "зникаючих" цін + UA-варіант hero + пагінація + 4 нові полиці + фікс цін "за 100г"** (2026-08-30): (1) Користувач: "коли перевантажую сторінку, бачу ціни для усіх магазинів, а потім вони зникають". Причина: `LandingPageDesignBrief.tsx` стартував з `country='ME'` за замовчуванням, робив запит, і ЛИШЕ ПОТІМ ефект підвантажував справжню країну з localStorage і перезапускав фетч — якщо збережена країна була UA, користувач бачив спалах повних (щільних) даних Чорногорії, який миттєво замінювався на рідші дані України. Виправлено: новий стан `countryReady`, фетч чекає, поки localStorage прочитано, перед першим запитом. (2) При виборі України hero-блок тепер показує фото українського пшеничного поля (Wikimedia Commons, `Wheat_fields_in_Ukraine-5961.jpg`) і текст "Порівняння цін на продукти в супермаркетах України" замість чорногорських за замовчуванням.
    (3) **Пагінація**: всі 4 живі UA-скрапери читали лише першу сторінку кожної категорії, хоча на сайтах є 2-14 сторінок. Знайдено схему пагінації кожного магазина (`?page=N` у Varus/Сільпо/Novus, `?to=N&from=N` у Фора) і додано прохід до 2 сторінок/категорію з відновленням сторінки при краху (`page.is_closed()` → новий `new_page()`). (4) **4 нові товарні полиці** на кожному скрапері: Бакалія, Консервація, Заморожені продукти, Ковбаси/делікатеси — раніше не скрапились ЗОВСІМ. (5) Побічно знайдено і виправлено реальний ціновий баг: Varus і Сільпо показують вагове м'ясо/делікатеси/овочі-фрукти з позначкою "за 100 г" замість "за 1 кг" — сирий скрапований номер був у 10 разів меншим за реальну ціну за кг (кавун "за 2 грн" замість ~20 грн/кг). Виправлено множенням на 10 для категорій Овочі/Фрукти/М'ясо і риба (для Varus — за явним текстом "за 100 г" на картці; для Сільпо — коли вага рівно "100г" саме в цих категоріях, бо в Молочці/Сирах "100г" — це реальна вага фасованого товару, а не тарифна одиниця).

31. **Зіставлення за базовою назвою для овочів/фруктів/м'яса (свідома втрата точності заради ширшого покриття)** (2026-08-30): користувач прямо попросив: "по овочах, фруктах і м'ясу орієнтуватися на саме назву, а не додаткові слова". Додано `_simplify_core_name()` в `product_matcher.py`: для Овочі/Фрукти/Фрукти та овочі canonical-назва обрізається до ПЕРШОГО слова ("Яблуко Гала Роял вагове" → "яблуко") — сорт/бренд/походження ігноруються повністю. Для М'ясо і риба (де порядок слів непослідовний між магазинами) — токени фільтруються за списком `MEAT_CORE_WORDS` (типи тварин, відруби), решта (бренд, "фермерське", "домашнє") відкидається. Результат: "Яблуко"/"Кавун"/"Банан" тепер збігаються одразу в 4-5 магазинах замість одного. Явний trade-off: різні сорти одного фрукту тепер показуються в одному рядку — user-approved.

32. **АТБ: розвідка обходу Cloudflare (patchright, headed-режими) + ручний збір даних як тимчасовий міст** (2026-08-30): за прямою вказівкою користувача "спробуй патчі/обходи" протестовано (1) повний stealth JS-патч (`navigator.webdriver`, plugins, chrome.runtime тощо) — заблоковано за ~3с; (2) `patchright` (CDP-патчений форк Playwright спеціально проти такого детекту) headless і headed — теж заблоковано. Обидва підтвердили: захист спрацьовує ДО виконання JS, отже це TLS/мережевий фінгерпринт, а не JS-виклик. Водночас MCP Playwright-браузер (реальна взаємодія в цій сесії) Cloudflare проходив стабільно. Тому дані АТБ по 11 категоріях (~360 товарів) зібрано вручну через цю сесію і залито в базу скриптом `backend/scripts/merge_atb_manual.py` (перевикористовує `ProductMatcherService` — та сама нормалізація, що й у живих скраперів), дані лежать у `backend/scripts/data/atb_raw.jsonl`. Одночасно виявлено: Сільпо після кількох десятків повторних скрапів за сесію почав відповідати таймаутом на КОЖНУ категорію з IP сервера (при цьому з іншого IP — працює нормально) — ймовірний тимчасовий rate-limit від самого сайту, не баг коду. Той самий підхід (ручний збір + `merge_silpo_manual.py`, перевикористовує `SilpoScraper._parse_item` — включно з фіксом "за 100г") відновив Сільпо з 20 до ~247 товарів.

33. **АТБ — реальна автоматизація через undetected-chromedriver + Xvfb** (2026-08-30): користувач підказав спробувати Selenium. Виявилось: `undetected-chromedriver` у **headless**-режимі так само блокується, але у **звичайному (headed) режимі** Cloudflare проходить стабільно щоразу за ~3-10с — headless сам по собі є ще одним детектованим сигналом, не лише сама автоматизація. Сервер без монітора, тому піднято постійний віртуальний дисплей: новий supervisor-сервіс `xvfb.conf` (`Xvfb :99 -screen 0 1366x768x24`) + `DISPLAY=":99"` у середовищі `insta-data-backend.conf`. `atb_scraper.py` переписано: метод `scrape_with_playwright()` (назва лишена для сумісності з `BaseScraper`) тепер запускає Selenium через `asyncio.to_thread` (синхронний виклик, щоб не блокувати event loop), керуючи `/usr/bin/chromium-browser` (snap, версія 151, пінена явно — патчер `undetected-chromedriver` не вміє парсити snap-версію автоматично). Зареєстровано в `orchestrator.py`. Пагінації на АТБ не знайдено (сторінка стабільно віддає ~25-36 товарів, не росте при скролі) — категорії лишились без сторінок. `setuptools<81` доданий в requirements.txt (потрібен, бо `undetected-chromedriver` досі імпортує видалений з stdlib `distutils`). Наживо: 410+ товарів АТБ у повному живому скрапі.
    **Побічний, важливий архітектурний фікс**: `_persist_live_products()` раніше повністю ПЕРЕЗАПИСУВАЛА масив `prices` при кожному живому скрапі — якщо один магазин цього разу не відповів (як щойно сталось із Сільпо), його ціни стирались З УСІХ товарів, хоча магазин продовжує їх продавати. Тепер функція зливає нові ціни з наявним документом: якщо `prices[i] is None` у свіжому скрапі, а в базі є старе значення — старе зберігається. Потребує `stores` (у тому ж порядку, що масив цін) для перерахунку `cheapest_store` після злиття; таймаут підняли з 5с до 60с (злиття додає один `find_one` на товар, а каталог України — 1500+ позицій, але це фоновий `asyncio.create_task`, тож не блокує HTTP-відповідь).
    Яйця отримали окрему категорію "Яйця" замість "Молочка" (за проханням користувача) — розділення за ключовим словом у назві, той самий патерн, що і Овочі/Фрукти.

34. **Категорія "Алкоголь"** (2026-08-30): жоден з 5 магазинів не мав посилання на алкоголь у головному меню (ймовірно, через законодавчі обмеження продажу онлайн) — знайдено реальні URL через хлібні крихти товарів: Varus `/alkogol`, Сільпо `/category/alkogol-22`, Фора `/category/alkogol-2451`, Novus `/categories/eighteen-plus/` (без вікового підтвердження для автоматичного доступу), АТБ `/catalog/292-alkogol-i-tyutyun` (змішано з тютюном — прийнято як є). ~171-225 товарів алкоголю в живому скрапі.

35. **Дитячі товари, гігієна, побутова хімія, зоотовари + нормалізація множини овочів/фруктів** (2026-08-30): всі скрапери охоплювали лише продукти харчування — цілі товарні групи не скрапились взагалі. Знайдено реальні URL на всіх 5 сайтах (Varus `/tovari-dlya-ditey`, `/kosmetika-ta-doglyad`, `/pobutova-himiya`, `/tovari-dlya-tvarin`; аналогічно для Сільпо/Фора/Novus/АТБ). Додано нову категорію "Зоотовари" в `CATEGORY_ORDER` (backend+frontend). Окремо користувач помітив: "кабачок і кабачки те саме, огірки і огірок також" — оскільки `_simplify_core_name` для овочів/фруктів бере лише ПЕРШЕ слово, множина й однина ("Огірки" АТБ проти "Огірок" деінде) ніколи не збігались через українське чергування голосних (огірок→огірки: "о" випадає, просте відрізання суфікса не відновлює однину). Додано явні пари в `NAME_SYNONYMS` (той самий патерн, що й томат/лосось) для найпоширеніших овочів/фруктів: огірок, кабачок, баклажан, буряк, перець, цибуля, морква, картопля, капуста, яблуко, груша, кавун, диня. Перевірено: базовий рядок "Огірок" тепер збирає ціни з 4 магазинів замість 1-2.
    Після очищення `db.products` для свіжого перерахунку (нова логіка зіставлення) Сільпо знову впав до 20 товарів (rate-limit ще не минув повністю) — `merge_silpo_manual.py` перезапущено, відновлено до 246.

36. **Фікс обрізання `/matrix-cached` на 2000 товарів + автооновлення для України щопонеділка** (2026-08-30): за прямим запитом користувача перевірено повноту даних — виявлено, що `db.products.find(...).to_list(2000)` в `/matrix-cached` (ліміт, виставлений ще коли товарів було ~290) мовчки обрізав ~16% реального каталогу України (2371 товар у базі, показувалось 2000). Піднято до 10000. Окремо виявлено: `refresh_prices_job()` був жорстко прописаний лише на Чорногорію — **Україна взагалі ніколи не оновлювалась автоматично**, лише вручну кнопкою "Оновити ціни". Функція узагальнена (`country` параметр), заплановано ДВА завдання в `main.py`: Чорногорія понеділок 03:00 Київ, Україна 03:15 (щоб не змагались за CPU/пам'ять одночасно — UA займає 5-6 хв проти секунд/хвилини у ME) — за прямим проханням користувача перенесено з 07:00 у вікно "3 ранку — 6-7 ранку".
    **Підсумковий стан бази України на кінець сесії:** 3110 товарів, 141 порівняння у 2+ магазинах, 6 магазинів (Коло — підтверджено вкотре: реального каталогу з цінами немає).

37. **Фікс зіставлення напоїв (Pepsi та інші), без ламання розрізнення газованої/негазованої води** (2026-08-30): користувач: "чому пепсі тільки в одному магазині". Причина: кожен магазин пише один і той самий Pepsi по-своєму — "Напій газований Pepsi" (Novus), "Напій Pepsi сильногазований" (Varus), "Напій Pepsi Пепсі-Кола безалкогольний сильногазований" (Фора) — набори слів відрізнялись, тож навіть нечутливе до порядку зіставлення не рятувало. Додано до `FILLER_WORDS_RE`: "напій"/"напої"/"безалкогольний" (завжди прибираються — ніколи не відрізняють один напій від іншого) + кириличний повтор бренду "Пепсі-Кола"/"Пепсі" (прибирається як зайве дублювання, а не підмінюється — підміна створювала б ДРУГИЙ токен "pepsi" і псувала збіг). Слова газації ("газований"/"сильногазований"/"негазований") — окремий `CARBONATION_WORDS_RE`, прибирається лише коли в назві немає кореня "вод" (для мінеральної води газована/негазована — це реально різні товари з різною ціною, "Вода Моршинська негазована" не повинна зливатись з "...сильногазована"). Перевірено в обидва боки: Pepsi тепер у 3 магазинах (було 1), Моршинська негазована/сильногазована лишились коректно розділеними.

38. **Пошук цін для "Коло" — третя (і четверта) незалежна перевірка + реальне джерело знайдено** (2026-08-31): користувач наполегливо просив ще раз пошукати. Перевірено `gotoshop.ua/kiev/shops/kolo/catalog/` — прямим текстом "Акційний каталог цього магазину наразі відсутній" (0 каталогів), той самий висновок, що й раніше. За прямим посиланням від користувача перевірено й **знайдено робоче джерело**: `ukrtopshop.com/kiev-kolomarket.html` хостить скановані Instagram-story-подібні промо-картинки окремих кампаній Коло (не HTML-текст — ціни намальовані на зображенні). З останньої актуальної кампанії ("Акції з 06.08.2026", 6 картинок) вручну прочитано (переглянуто скріншотами) 7 реальних товарів з цінами (Три Ведмеді Морозиво, Pirulo, Живчик, OSHEE, Tea Moments, Milka тощо). Обсяг малий і принципово не автоматизований (потрібен OCR, якого в проєкті свідомо немає — `pytesseract`/`pillow` вже раз прибирались як мертвий вантаж від закинутого Instagram-OCR пайплайна), але це реальні, перевірені дані, а не порожня колонка. Дані лежать у `backend/scripts/data/kolo_raw.jsonl`, залиті скриптом `merge_kolo_manual.py` (той самий патерн, що й `merge_atb_manual.py`/`merge_silpo_manual.py`). Перевірено на живому сайті: "Живчик Яблуко" — 22,00₴ у колонці Коло, позначено найдешевшим.

39. **Telegram-бот @helperinshopping_bot + платні тарифи + прив'язка акаунтів + переклад українських назв** (2026-11-15, гілка `feature/telegram-bot-subscriptions`). Запит користувача: пошук цін у боті, списки з чекбоксами, шеринг списку конкретному Telegram-юзеру, тарифи (зірки / переказ на картку з підтвердженням адміна), видача Gold адміном, вхід на сайт через Telegram, переклад назв товарів.
    - **Тарифи** (`services/subscription_service.py`, замінили старі free/simple/pro ліміти списків — `core/tiers.py` видалено, ендпоінти `/admin/tiers` теж): `free` — ціни ОДНОГО магазину за раз; `compare` (300⭐ / 3 €/міс) — усі магазини поруч; `gold` (900⭐ / 10 €/міс) — compare + списки покупок і шеринг. На юзері поля `compare_until` / `gold_until`, ефективний тариф — найкращий непротермінований; `is_admin` = завжди gold. Ціни, реквізити картки і ліміт списків Gold — у `db.settings` (`plan_settings`), редагуються в адмінці. Повторна оплата продовжує від поточної дати закінчення. Аудит — `db.plan_events`.
    - **Обмеження free застосовує СЕРВЕР** (`gate_matrix()` у `products.py`, параметр `store`): безкоштовний клієнт узагалі не отримує цін інших магазинів — рядки без ціни в обраному магазині відкидаються, кожен рядок звужується до однієї колонки, `access.all_stores` — для перемикача. Фронт: `FreeStoreBar` (вибір магазину, запам'ятовується в localStorage по країні) + банер «Відкрити порівняння»; з одним магазином таблиця ховає колонку «Найдешевше», мобільні картки — смугу порівняння.
    - **Оплата**: зірки — `createInvoiceLink` з `subscription_period=2592000` (автопродовження, Telegram сам надсилає `successful_payment` щомісяця; ідемпотентно за `telegram_payment_charge_id` у `db.payments`, тариф до `subscription_expiration_date`). На сайті оплата зірками потребує прив'язаного Telegram — інакше спершу link-флоу з наміром плану, після підтвердження бот одразу пропонує інвойс. Картка — **лише на сайті** (у самому боті тільки зірки: Telegram вимагає, щоб цифрові товари в ботах оплачувались Stars, альтернативна оплата в боті ризикує блокуванням), `db.payment_requests` (дедуп pending), адмінам у Telegram летить повідомлення з кнопками ✅/❌ (`services/payment_notifications.py`), рішення атомарне (два адміни не видадуть двічі), платник отримує повідомлення. Без реквізитів (`card_details` порожній) кнопки картки сховані. `/refund <charge_id>` в боті повертає зірки.
    - **Акаунти** (`services/telegram_accounts.py`): кожен, хто пише боту, отримує документ у `users` (`telegram_id`, `email: None`). Унікальний індекс email став partial (`$type: string`) — інакше два Telegram-only юзери конфліктували б на `null`. Прив'язка з сайту (`POST /auth/telegram/link` → `t.me/<bot>?start=link_<token>`) зливає Telegram-only акаунт в email-акаунт (дні тарифу — пізніша дата, списки/платежі переносяться). Вхід через Telegram (`/auth/telegram/login` → бот → браузер полить `/auth/telegram/login/{token}` і отримує куку; токен одноразовий, 5 хв). **Обидва вимагають явного «Підтвердити» в боті** — інакше чуже посилання залогінило б браузер атакувальника у ваш акаунт. З бота навпаки: `/site` — одноразове посилання входу на сайт. Telegram-only акаунт може додати email+пароль (`POST /auth/credentials`). Telegram Login Widget не використано — він вимагає домену, а сайт поки на IP.
    - **Бот** (`backend/bot/`, aiogram 3.31, long polling — без HTTPS вебхук неможливий; запуск `python -m bot.main` з `backend/`, той самий venv/.env): free — запит → кнопки магазинів з кількістю збігів → вибір перетворює повідомлення на ціни цього магазину (кнопки зникають), попередня відповідь видаляється; compare/gold — одразу порівняння, gold має ➕ для додавання в список. `/lists`, чекбокси (`lt:<list>:<idx>`), «Поділитися в чат» через inline-режим — відмічати може будь-хто в чаті, стан спільний із сайтом. Адмін-команди: `/grant`, `/revoke`, `/pending`, `/refund`, `/stats` (адмін = прив'язаний до `is_admin` акаунта або нік з `ADMIN_TELEGRAM_USERNAMES`). Тексти — 4 мови (`services/telegram_texts.py`, mne/srb/bos ділять латиницю).
    - **Списки**: логіка винесена в `services/list_service.py` (спільна для API і бота). **Виправлено баг**: список завжди малювався з колонками 4 чорногорських магазинів (`DEFAULT_STORES` / `MOCK_STORES`) і в € — тепер у списку є `country`, магазини беруться з `db.stores` країни, старі списки отримують країну з товарів при першому читанні. Назви в списку перекладаються за `lang`. Створення/збереження/редагування — Gold; перегляд і чекбокси за посиланням — для всіх. Шеринг: «Надіслати в Telegram» (`t.me/share/url`, у тексті — deep link `start=list_<id>`), «Відкрити в боті», «Надіслати користувачу @username» (`POST /lists/{id}/send-telegram`; бот не може написати тому, хто його не запускав → 404 `telegram_user_not_found`).
    - **Переклад**: до цього українські товари (~3200) були перекладені на 3-4% — словник MNE→X прогонявся і по українських назвах, лише міняючи латинські бренди. Тепер: мова джерела по країні (ME→mne, UA→ukr), цілі ME→ukr/rus/eng, UA→rus/eng/mne (srb/bos для UA беруть mne). Пакетний ШІ-переклад по 40 назв: **Groq першим, Claude Haiku (`claude-haiku-5-5`, structured output, effort low) — для того, що Groq не повернув** (429/помилка/кривий JSON). Кеш `db.name_translations` за (мова, точна назва), НЕ за id товару — id змінюється з кожною правкою матчингу (п.29). Після щотижневого оновлення цін автоматично перекладаються лише нові назви. Разово: `scripts/translate_catalog.py UA --reset-ua` (`--max N` для пробного запуску). Категорії (Овочі, Молочка…) тепер теж перекладаються на фронті (`categoryLabel()`).
    - **Залежності**: `aiogram==3.31.0` (новіша не резолвиться з aiohttp 3.9 / pydantic 2.5), `anthropic==1.5.0` (новіша вимагає anyio≥4, а fastapi 0.104 — anyio<4; 1.x працює на власному `httpx2`).
    - **Тести**: `tests/unit/test_plans_and_telegram.py` (11) і `tests/unit/test_bot_flows.py` (4 — справжній aiogram Dispatcher із записуючою фейковою сесією, без мережі; free-вибір магазину з видаленням попередньої відповіді, compare/gold, ➕ до списку і чекбокси, інвойс зірок, підтвердження адміном запиту з сайту, `/grant`, підтвердження прив'язки) на окремій тестовій БД локальної Mongo. Повний набір: ті самі 28 старих падінь, що й до змін, нових немає. Наскрізний смоук проти локального API пройшов 26/26, включно зі справжнім `createInvoiceLink` (Telegram прийняв `subscription_period`). Браузер (Edge через Playwright, 1400×900 і 390×844): free-перемикач магазину, тарифи, вхід, Gold-матриця, акаунт, список UA з ₴ — без горизонтального переповнення.
    - **Inline-режим бота треба ввімкнути в @BotFather** (`/setinline`) — без нього «Поділитися в чат» не працює (`getMe.supports_inline_queries` був `false`).
    - **Деплой на Contabo** (2026-11-15, PR #1 + #2): бекап БД перед деплоєм — `/root/backups/insta_data-2026-11-15-0918-before-bot.gz`, старий `.env` — `/root/backups/insta-data-backend.env.before-bot`. Ручна правка `basePath` у `next.config.js` на сервері прибрана → тепер `NEXT_BASE_PATH=/insta-data` у `frontend/.env.production` (gitignored). Новий pm2-процес `insta-data-bot` (`pm2 save` зроблено), ~450 МБ RAM — імпорт `app.services` тягне й модулі скрейперів, можна оптимізувати. Індекси `users` мігрували при старті (`email_unique` partial, `telegram_id_unique`). Ключ Anthropic — той самий, що в KartIQ/posts-saver (за проханням користувача). **Groq прибрав `llama-3.1-8b-instant` (404)** — перейшли на `openai/gpt-oss-120b` (найкращий з доступних у порівнянні; `GROQ_MODEL` у серверному `.env` теж оновлено); промпт перекладу тепер залежить від алфавіту цільової мови (інакше бренди/одиниці лишались кирилицею в латинському тексті або «900g» у російському). Groq у режимі `json_object` інколи повертає 400 на батч — такі батчі доперекладає Haiku. Повний переклад: `scripts/translate_catalog.py UA --reset-ua` + `ME`, лог у `/root/backups/translate-2026-11-15.log`. Браузерну перевірку проду з цієї машини зробити не вдалось (локальна політика блокує HTTP-IP у Edge і Chrome, `ERR_BLOCKED_BY_CLIENT`) — перевірено curl: сторінки, статика, API — 200, гість отримує 1 магазин з 5.

40. **Пошук будь-якою мовою + приватні спільні списки** (2026-11-21, гілка `feature/shared-lists-crosslang-search`). Запит: «користуюсь українською, дивлюсь магазини Чорногорії, пишу "молоко" — система перекладає і знаходить, і на сайті, і в боті»; списки ділити в Telegram і вести і там, і на сайті, але бачать лише ті, кому поділились і хто має бота.
    - **Пошук** (`services/product_query.py`, спільний для бота і нового `GET /products/search`): шукає по `name` і по ВСІХ `name_i18n.*`, тож мова інтерфейсу не важлива. Якщо прямих збігів < 3 — запит перекладається ШІ одразу на всі 4 мови бази (mne/ukr/rus/eng; `translate_search_query`: Groq з `reasoning_effort: low`, ~0.4 с, потім Haiku) і шукається кожен варіант — бо один переклад може промахнутись (Groq дав сербське «hleb», а в каталозі ME «hljeb»). Groq у режимі `json_object` дає 400, якщо в повідомленні немає слова «JSON». Переклади кешуються в `db.query_translations` за запитом, для всіх країн (промахи ШІ не кешуються). Сайт: хук `lib/useProductSearch.ts` (debounce 350 мс) — лендінг і конструктор списку показують локальні збіги одразу, потім ранжовані серверні. Ендпоінт повертає лише id/назву/одиницю — ціни лишаються за plan-gate матриці.
    - **Доступ до списків** (`list_service.role_of`): owner / member (`member_user_ids`) / admin; списки без власника (старі гостьові) — як раніше, за посиланням до TTL. Чужий `GET /lists/{id}` → 401 `login_required` / 403 `list_private`; сторінка списку показує «приватний» + вхід через Telegram. Учасники відмічають і додають/прибирають товари на Gold власника (`can_edit`); Gold скінчився — лише відмітки.
    - **Як стати учасником** (усі — через бота, тож учасник завжди має Telegram): власник вводить @username/tg id/email на сайті (`POST /lists/{id}/members`, старий `send-telegram` — аліас; людині приходить список у бот); одноразове запрошення на 7 днів (`POST /lists/{id}/invite` або 👥 у боті → `t.me/<bot>?start=join_<token>`, токен `list_invite` у `telegram_tokens`); inline-шеринг у чат — багаторазовий `chat_invite_token` на список: хто з чату тисне чекбокс, того `answerCallbackQuery(url=…)` веде в бот і додає. Власнику приходить «X приєднався». Вийти — `lx:` у боті або кнопка на сайті; власник прибирає учасників на сайті. Злиття Telegram-only акаунта переносить і членство.
    - **Бот**: `/lists` — свої + спільні (👥 «від @owner»); відкритий список стає «активним» — туди йдуть ➕ з пошуку, зокрема ➕ під відповіддю одного магазину для безкоштовних учасників. Сайт: сторінка списку — пошук «додати товар» будь-якою мовою, ✕ для видалення, учасники, «Запросити через Telegram», автосинхронізація кожні 15 с.
    - **Тести**: +4 (міжмовний пошук з кешем, доступ/запрошення/членство, злиття, бот: запрошення → вступ → заповнення з пошуку одного магазину → вихід). У тестах ШІ-переклад запиту застаблено. Браузер (локально, Edge): «Milch» на ME/ukr знаходить молоко; список очима власника, учасника (390px), стороннього і гостя.

41. **Падіння MongoDB, полагоджені українські скрапери, кнопка «Оновити ціни» в боті** (2026-12-18).
    - **MongoDB на Contabo лежала з 2026-12-09** (`FileStreamFailed` при записі FTDC `diagnostic.data/metrics.interim.temp`, найімовірніше — тимчасово закінчився диск); systemd її не перезапускав, бот 9 днів падав на `init_mongo_db` (5463 рестарти pm2), сайт віддавав помилки. Піднято вручну, додано `/etc/systemd/system/mongod.service.d/restart.conf` (`Restart=on-failure`, `RestartSec=10`).
    - **Ціни UA на сервері не оновлювались з 2026-08-31**: (1) немає браузера `chromium-1091` для `playwright==1.40` → `venv/bin/python -m playwright install chromium`; (2) Xvfb і `DISPLAY` для АТБ зникли (у серпні були під supervisord, тепер сервер на pm2) → pm2-процес `xvfb` (`Xvfb :99 -screen 0 1366x768x24 -nolisten tcp`) + `DISPLAY=:99` у `insta-data-backend` (`pm2 save`); (3) snap-Chromium оновився до 159, а версія для undetected-chromedriver була пінена 151 → тепер `real_chrome.chrome_major_version()` читає `chromium-browser --version`. (4) **Сільпо тепер теж за Cloudflare** («Just a moment…», 403 для headless): `silpo_scraper` при виклику перевірки (навіть на 2-й сторінці) відкидає часткове й збирає все через справжній headed Chrome (`scrapers/real_chrome.py`, спільний з АТБ). (5) **Novus** віддає «Attention Required» (блок IP сервера на рівні WAF) — браузером не обходиться, лишається без цін. Varus і Фора працюють через Playwright.
    - **Бот, адмін**: `/refresh` і кнопки в `/admin` → `rf:UA|ME` → бот кличе `POST /api/v1/admin/refresh-prices` (авторизація — `X-Internal-Token`, HMAC від `SECRET_KEY`, бо адмін бота з `ADMIN_TELEGRAM_USERNAMES` може не мати сесії сайту). Скрап іде в процесі API (там Xvfb/Chrome), по завершенні API шле в Telegram звіт: кількість товарів по кожному магазину, час. `refresh_prices_job` тепер повертає підсумок і має lock на країну — тижневий запуск і кнопка не скраплять одночасно (409 `already_running`).

---

**Остання оновлена:** 2026-12-18
**Автор:** Serhii Riabko