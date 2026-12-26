"""تنظیمات عمومی درمانگاه."""
from datetime import datetime, time, timedelta

APP_NAME = "سامانه مدیریت درمانگاه"
APP_VERSION = "2.0"

CLINIC_OPEN = time(8, 0)      # شروع ساعت کاری
CLINIC_CLOSE = time(20, 0)    # پایان ساعت کاری
SLOT_MINUTES = 30             # طول هر نوبت


def time_slots() -> list[time]:
    """همه‌ی ساعت‌های قابل نوبت‌گیری در یک روز."""
    today = datetime.today()
    current = datetime.combine(today, CLINIC_OPEN)
    end = datetime.combine(today, CLINIC_CLOSE)
    slots = []
    while current < end:
        slots.append(current.time())
        current += timedelta(minutes=SLOT_MINUTES)
    return slots
