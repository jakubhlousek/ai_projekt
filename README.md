# ai_projekt - Linux Master Class

## Co aplikace dela
Jedna se o webovou aplikaci pro testovani znalosti linuxovych prikazu. Aplikace generuje otazky a vyhodnocuje odpovedi. Klicovym prvkem je integrace LLM (Gemma 3), ktera funguje jako virtualni ucitel a vysvetluje uzivateli jeho chyby v realnem case. Veskera historie odpovedi a hodnoceni AI se uklada do databaze Redis.

## Pouzite technologie
- Backend: Python (FastAPI, Uvicorn, Requests)
- Frontend: HTML, Vanilla JS
- Databaze: Redis (pro ukladani historie interakci, slouzi jako druhy kontejner)
- AI: Model gemma3:27b volany pres OpenAI API
- Infrastruktura: Docker (compose.yml) pripraveny pro nasazeni na kurim.ithope.eu

## Jak aplikaci spustit (Varianta A)
Aplikace je pripravena pro prime nasazeni pres skolni portal:
1. Repozitar obsahuje platny compose.yml v korenovem adresari.
2. System automaticky dosadi promenne prostredi pro pripojeni k AI.
3. Databaze bezi jako samostatna sluzba (db) a aplikace do ni realne zapisuje data.
