# Kindle dashboard

Ve anh dashboard (Python + Pillow) cho Kindle Paperwhite 10 (1072x1448) tu du lieu Google Apps Script,
dang len GitHub Pages bang GitHub Actions.

- `render.py` – ve anh. `python render.py --sample` de ve bang du lieu mau.
- `.github/workflows/dashboard.yml` – lich chay (8h-24h VN: 15 phut/lan, dem: 4 tieng/lan).
- `fonts/` – phong Be Vietnam Pro (giay phep SIL OFL, xem `fonts/OFL.txt`).

Cac gia tri bi mat nam trong **Settings → Secrets and variables → Actions**, khong nam trong code:
`APPS_SCRIPT_URL`, `APPS_SCRIPT_TOKEN`, `PAGES_SECRET`.
