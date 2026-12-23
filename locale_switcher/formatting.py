from datetime import datetime


def build_preview(code: str) -> str:
    fmt_map = {
        "it-IT": ("%d/%m/%Y", "%H:%M", "1.234,56 €"),
        "ja-JP": ("%Y/%m/%d", "%H:%M", "¥1,234"),
        "en-US": ("%m/%d/%Y", "%I:%M %p", "$1,234.56"),
        "en-GB": ("%d/%m/%Y", "%H:%M", "£1,234.56"),
        "de-DE": ("%d.%m.%Y", "%H:%M", "1.234,56 €"),
        "fr-FR": ("%d/%m/%Y", "%H:%M", "1 234,56 €"),
        "zh-CN": ("%Y/%m/%d", "%H:%M", "¥1,234.56"),
    }
    date_fmt, time_fmt, num_ex = fmt_map.get(code, ("%Y-%m-%d", "%H:%M", "1,234.56"))
    now = datetime.now()
    return f"📅 {now.strftime(date_fmt)}   🕐 {now.strftime(time_fmt)}   💰 {num_ex}"
