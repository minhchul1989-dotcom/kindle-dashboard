# -*- coding: utf-8 -*-
"""
Ve anh dashboard cho Kindle Paperwhite 10 (1072 x 1448, anh xam).

Cach dung:
  python render.py --sample            # ve bang du lieu mau -> out/dashboard.png
  python render.py                     # doc that tu Apps Script
     (can 2 bien moi truong APPS_SCRIPT_URL va APPS_SCRIPT_TOKEN,
      tren GitHub chung nam trong Secrets - KHONG dan vao code)
"""
import json, os, sys, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFont

W, H = 1072, 1448
M = 48                                   # le trai/phai
VN = timezone(timedelta(hours=7))        # Viet Nam khong doi gio mua he
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
BLACK, DARK, MID, LIGHT, WHITE = 0, 60, 120, 200, 255
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]

_fonts = {}
def F(size, weight="Regular"):
    key = (size, weight)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(
            os.path.join(FONT_DIR, f"BeVietnamPro-{weight}.ttf"), size)
    return _fonts[key]


# ------------------------------------------------------------------ du lieu
def sample_data(now):
    reset_week = (now + timedelta(days=4, hours=20)).astimezone(timezone.utc)
    reset_5h = (now + timedelta(hours=2, minutes=40)).astimezone(timezone.utc)
    return {
        "ok": True,
        "generated_at": now.astimezone(timezone.utc).isoformat(),
        "calendar": {
            "today": [
                {"title": "Họp giao ban phòng Media", "all_day": False, "start": "09:00", "end": "09:30"},
                {"title": "Duyệt video KOC tuần này", "all_day": False, "start": "14:00", "end": "15:00"},
                {"title": "Live TikTok balo mầm non", "all_day": False, "start": "20:00", "end": "22:00"},
            ],
            "tomorrow": [
                {"title": "Nhập hàng bình nước", "all_day": True, "start": None, "end": None},
            ],
        },
        "tasks": [
            {"title": "Chốt giá set quà Tết", "due": now.strftime("%Y-%m-%d")},
            {"title": "Gửi mẫu cho 5 KOC mới", "due": (now + timedelta(days=1)).strftime("%Y-%m-%d")},
            {"title": "Đối soát tiền về Shopee", "due": None},
            {"title": "Chụp ảnh mũ mẫu mới", "due": None},
            {"title": "Trả lời tin nhắn Zalo khách sỉ", "due": None},
            {"title": "Kiểm tra tồn kho tất", "due": None},
        ],
        "claude": {
            "summary": {"week": 37, "week_resets": reset_week.isoformat(),
                        "five_hour": 62, "five_hour_resets": reset_5h.isoformat(),
                        "fable": 18, "fable_resets": reset_week.isoformat()},
            "fetched_at": (now - timedelta(minutes=4)).isoformat(),
        },
        "sales": {
            "data": {"channels": [
                {"name": "TikTok Shop", "revenue": 12450000, "orders": 38},
                {"name": "Shopee 1989KIDS", "revenue": 8920000, "orders": 27},
                {"name": "Shopee Kidora", "revenue": 3150000, "orders": 11},
            ]},
            "received_at": (now - timedelta(minutes=20)).astimezone(timezone.utc).isoformat(),
        },
    }


def fetch_data():
    url = os.environ.get("APPS_SCRIPT_URL", "").strip()
    tok = os.environ.get("APPS_SCRIPT_TOKEN", "").strip()
    if not url or not tok:
        sys.exit("Thieu APPS_SCRIPT_URL / APPS_SCRIPT_TOKEN (dat trong GitHub Secrets).")
    full = url + ("&" if "?" in url else "?") + "token=" + urllib.parse.quote(tok)
    for attempt in range(1, 4):          # Apps Script doi khi cham: thu lai 3 lan
        try:
            with urllib.request.urlopen(full, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except Exception as e:
            print(f"Lan {attempt}: loi doc Apps Script: {type(e).__name__}")
            if attempt == 3:
                sys.exit("Khong doc duoc Apps Script sau 3 lan.")
    if not data.get("ok"):
        sys.exit(f"Apps Script tu choi: {data.get('error')}  (kiem tra token)")
    return data


# ------------------------------------------------------------------ tien ich
def parse_dt(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(VN)
    except ValueError:
        return None


def money(v):
    return f"{int(round(v)):,}".replace(",", ".") + "đ"


def tw(d, text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def fit(d, text, font, maxw):
    if tw(d, text, font) <= maxw:
        return text
    while text and tw(d, text + "…", font) > maxw:
        text = text[:-1]
    return text.rstrip() + "…"


def ago(now, t):
    if not t:
        return "chưa có"
    mins = int((now - t).total_seconds() // 60)
    if mins < 1:
        return "vừa xong"
    if mins < 60:
        return f"{mins} phút trước"
    if mins < 48 * 60:
        return f"{mins // 60} giờ trước"
    return f"{mins // 1440} ngày trước"


def until(now, t):
    secs = max(0, int((t - now).total_seconds()))
    d, h, m = secs // 86400, secs % 86400 // 3600, secs % 3600 // 60
    if d:
        return f"còn {d} ngày {h} giờ"
    if h:
        return f"còn {h} giờ {m} phút"
    return f"còn {m} phút"


def bar(d, x, y, w, h, pct, border=4):
    d.rectangle([x, y, x + w, y + h], outline=BLACK, width=border, fill=WHITE)
    if pct:
        fw = int((w - 2 * border) * max(0, min(100, pct)) / 100)
        if fw > 0:
            d.rectangle([x + border, y + border, x + border + fw, y + h - border], fill=BLACK)


def section_title(d, x, y, text, size=36):
    d.text((x, y), text, font=F(size, "Bold"), fill=BLACK)


def hline(d, y, x0=M, x1=W - M, width=2, fill=MID):
    d.line([x0, y, x1, y], fill=fill, width=width)


# ------------------------------------------------------------------ ve
def render(data, now, out_path):
    img = Image.new("L", (W, H), WHITE)
    d = ImageDraw.Draw(img)

    # ---- dau trang
    d.text((M, 28), f"{THU[now.weekday()]}, {now:%d/%m}", font=F(36, "SemiBold"), fill=BLACK)
    t = f"cập nhật {now:%H:%M}"
    d.text((W - M - tw(d, t, F(32)), 32), t, font=F(32), fill=DARK)
    hline(d, 92, width=3, fill=BLACK)

    claude = data.get("claude") or {}
    s = claude.get("summary") or {}

    # ---- TUAN NAY (thật to)
    y0 = 108
    section_title(d, M, y0, "CLAUDE · TUẦN NÀY", 38)
    week = s.get("week")
    big = "—" if week is None else f"{week}%"
    d.text((M - 6, y0 + 22), big, font=F(230, "ExtraBold"), fill=BLACK)
    bx = M + tw(d, big, F(230, "ExtraBold")) + 44

    reset = parse_dt(s.get("week_resets"))
    elapsed = None
    if reset:
        start = reset - timedelta(days=7)
        elapsed = max(0.0, min(100.0, (now - start).total_seconds() / (7 * 86400) * 100))
        d.text((bx, y0 + 70), "Đặt lại", font=F(32), fill=DARK)
        d.text((bx, y0 + 106), f"{THU[reset.weekday()]} {reset:%d/%m}", font=F(44, "Bold"), fill=BLACK)
        d.text((bx, y0 + 158), f"lúc {reset:%H:%M}", font=F(44, "Bold"), fill=BLACK)
        d.text((bx, y0 + 214), until(now, reset), font=F(32), fill=DARK)

    by, bh = 372, 72
    bar(d, M, by, W - 2 * M, bh, week, border=5)
    if elapsed is not None:
        mx = M + 5 + int((W - 2 * M - 10) * elapsed / 100)
        # vạch thời gian: viền đen, lõi trắng để thấy được cả trên phần đã tô đen
        d.rectangle([mx - 6, by - 18, mx + 6, by + bh + 18], fill=BLACK)
        d.rectangle([mx - 2, by - 14, mx + 2, by + bh + 14], fill=WHITE)
        d.polygon([(mx - 16, by + bh + 34), (mx + 16, by + bh + 34), (mx, by + bh + 18)], fill=BLACK)
        label = f"đã trôi {round(elapsed)}% thời gian"
        lw = tw(d, label, F(32, "SemiBold"))
        lx = min(max(M, mx - lw // 2), W - M - lw)
        d.text((lx, by + bh + 38), label, font=F(32, "SemiBold"), fill=BLACK)
        if week is not None:
            diff = round(elapsed - week)
            msg = (f"Còn dư {diff}% so với nhịp thời gian" if diff >= 0
                   else f"Vượt nhịp {-diff}% — nên dùng chậm lại")
            d.text((M, by + bh + 86), msg, font=F(30), fill=DARK)
    hline(d, 584)

    # ---- Phien 5 gio | Fable
    y1 = 600
    colw = (W - 2 * M - 40) // 2
    for i, (title, pct, rst, empty_msg) in enumerate([
        ("PHIÊN 5 GIỜ", s.get("five_hour"), parse_dt(s.get("five_hour_resets")), "chưa mở phiên"),
        ("FABLE (TUẦN)", s.get("fable"), parse_dt(s.get("fable_resets")), "không có hạn mức"),
    ]):
        x = M + i * (colw + 40)
        section_title(d, x, y1, title, 32)
        d.text((x - 3, y1 + 34), "—" if pct is None else f"{pct}%", font=F(96, "ExtraBold"), fill=BLACK)
        bar(d, x, y1 + 150, colw, 28, pct, border=3)
        if pct is None:
            sub = empty_msg
        elif rst and i == 0:
            sub = f"đặt lại {rst:%H:%M} · {until(now, rst)}"
        elif rst:
            sub = f"đặt lại {THU[rst.weekday()]} {rst:%d/%m}"
        else:
            sub = ""
        d.text((x, y1 + 186), fit(d, sub, F(28), colw), font=F(28), fill=DARK)
    d.line([W // 2, y1 + 6, W // 2, y1 + 220], fill=LIGHT, width=2)
    hline(d, 840)

    # ---- Doanh so hom nay
    y2 = 856
    sales = (data.get("sales") or {}).get("data") or {}
    chans = sales.get("channels") or []
    section_title(d, M, y2, "DOANH SỐ HÔM NAY", 32)
    if chans:
        total = sum(c.get("revenue") or 0 for c in chans)
        tt = money(total)
        d.text((W - M - tw(d, tt, F(44, "ExtraBold")), y2 - 8), tt, font=F(44, "ExtraBold"), fill=BLACK)
        for k, c in enumerate(chans[:3]):
            yy = y2 + 50 + k * 46
            d.text((M, yy), fit(d, c.get("name", "?"), F(34, "SemiBold"), 430), font=F(34, "SemiBold"), fill=BLACK)
            if c.get("orders") is not None:
                od = f"{c['orders']} đơn"
                d.text((M + 520 - tw(d, od, F(32)), yy + 2), od, font=F(32), fill=DARK)
            rv = money(c.get("revenue") or 0)
            d.text((W - M - tw(d, rv, F(36, "Bold")), yy), rv, font=F(36, "Bold"), fill=BLACK)
    else:
        d.text((M, y2 + 56), "Chưa có số liệu — sẽ nối sau", font=F(32), fill=MID)
    hline(d, 1050)

    # ---- Lich hom nay | Viec can lam
    y3 = 1064
    cal = (data.get("calendar") or {})
    today = cal.get("today") or []
    tomorrow = cal.get("tomorrow") or []
    tasks = data.get("tasks") or []
    lx, lw_ = M, 470
    rx, rw = M + lw_ + 40, W - 2 * M - lw_ - 40
    d.line([rx - 20, y3 + 6, rx - 20, H - 70], fill=LIGHT, width=2)
    row, maxy = 44, H - 66

    section_title(d, lx, y3, "LỊCH HÔM NAY", 32)
    yy = y3 + 50
    if not today:
        d.text((lx, yy), "Không có lịch", font=F(30), fill=MID)
        yy += row
    for ev in today:
        if yy + row > maxy - row:
            d.text((lx, yy), f"+{len(today) - today.index(ev)} lịch nữa", font=F(28), fill=DARK)
            yy += row
            break
        tm = "Cả ngày" if ev.get("all_day") else (ev.get("start") or "")
        d.text((lx, yy), tm, font=F(30, "Bold"), fill=BLACK)
        d.text((lx + 112, yy), fit(d, ev.get("title", ""), F(30), lw_ - 112), font=F(30), fill=BLACK)
        yy += row
    if tomorrow and yy + row <= maxy:
        d.text((lx, yy + 6), f"Ngày mai: {len(tomorrow)} lịch", font=F(28), fill=DARK)

    section_title(d, rx, y3, "VIỆC CẦN LÀM", 32)
    if tasks:
        cnt = str(len(tasks))
        d.text((rx + rw - tw(d, cnt, F(32, "Bold")), y3), cnt, font=F(32, "Bold"), fill=DARK)
    yy = y3 + 50
    today_s = now.strftime("%Y-%m-%d")
    if not tasks:
        d.text((rx, yy), "Không còn việc nào 🎉".replace(" 🎉", ""), font=F(30), fill=MID)
    for k, t in enumerate(tasks):
        if yy + row > maxy - (row if k < len(tasks) - 1 else 0):
            d.text((rx, yy), f"+{len(tasks) - k} việc nữa", font=F(28), fill=DARK)
            break
        d.rectangle([rx, yy + 8, rx + 24, yy + 32], outline=BLACK, width=3)
        due = t.get("due")
        tag = ""
        if due and due < today_s:
            tag = " (trễ)"
        elif due == today_s:
            tag = " (hôm nay)"
        font = F(30, "SemiBold") if tag else F(30)
        d.text((rx + 38, yy), fit(d, t.get("title", "") + tag, font, rw - 38), font=font, fill=BLACK)
        yy += row

    # ---- chân trang: tuổi dữ liệu
    hline(d, H - 58, width=2, fill=BLACK)
    c_at = parse_dt(claude.get("fetched_at"))
    foot = f"Số Claude: {ago(now, c_at)}"
    if c_at and (now - c_at) > timedelta(minutes=40):
        foot = "⚠ " + foot + " (máy tính đang tắt?)"
    d.text((M, H - 48), foot, font=F(26), fill=DARK)

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    img.save(out_path, optimize=True)
    print("Da ve:", out_path)


def main():
    now = datetime.now(VN)
    out = os.path.join(HERE, "out", "dashboard.png")
    data = sample_data(now) if "--sample" in sys.argv else fetch_data()
    render(data, now, out)


if __name__ == "__main__":
    main()
