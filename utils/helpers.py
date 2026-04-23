from datetime import datetime, date, time
from typing import Optional

from config.settings import STATES, RESERVATION_STATES


class StatusDisplay:
    SEAT_STATE_DISPLAY = {
        STATES["AVAILABLE"]: ("空闲", "空闲"),
        STATES["RESERVED"]: ("已预约", "预约"),
        STATES["IN_USE"]: ("使用中", "使用"),
        STATES["LOCKED"]: ("已锁定", "锁定"),
        STATES["TIMEOUT"]: ("超时待释放", "超时"),
    }
    
    RESERVATION_STATUS_DISPLAY = {
        RESERVATION_STATES["PENDING"]: "已预约",
        RESERVATION_STATES["CHECKED_IN"]: "已签到",
        RESERVATION_STATES["COMPLETED"]: "已完成",
        RESERVATION_STATES["TIMEOUT"]: "已超时",
        RESERVATION_STATES["CANCELLED"]: "已取消",
    }
    
    @classmethod
    def get_seat_state_display(cls, state: str, short: bool = False) -> str:
        display = cls.SEAT_STATE_DISPLAY.get(state, ("未知", "未知"))
        return display[1] if short else display[0]
    
    @classmethod
    def get_reservation_status_display(cls, status: str) -> str:
        return cls.RESERVATION_STATUS_DISPLAY.get(status, "未知")


class DateTimeHelper:
    @staticmethod
    def format_date(dt_val) -> str:
        if isinstance(dt_val, str):
            try:
                dt_val = date.fromisoformat(dt_val)
            except ValueError:
                return dt_val
        if isinstance(dt_val, date):
            return dt_val.strftime("%Y-%m-%d")
        return str(dt_val)
    
    @staticmethod
    def format_time(t_val) -> str:
        if isinstance(t_val, str):
            try:
                if len(t_val.split(':')) >= 3:
                    t_val = time.fromisoformat(t_val)
                else:
                    parts = t_val.split(':')
                    t_val = time(int(parts[0]), int(parts[1]) if len(parts) > 1 else 0)
            except ValueError:
                return t_val
        if isinstance(t_val, time):
            return t_val.strftime("%H:%M")
        return str(t_val)
    
    @staticmethod
    def format_datetime(dt_val) -> str:
        if isinstance(dt_val, str):
            try:
                if ' ' in dt_val:
                    dt_val = datetime.strptime(dt_val, "%Y-%m-%d %H:%M:%S")
                else:
                    dt_val = datetime.fromisoformat(dt_val)
            except ValueError:
                return dt_val
        if isinstance(dt_val, datetime):
            return dt_val.strftime("%Y-%m-%d %H:%M")
        return str(dt_val)
    
    @staticmethod
    def format_date_chinese(dt_val) -> str:
        if isinstance(dt_val, str):
            try:
                dt_val = date.fromisoformat(dt_val)
            except ValueError:
                return dt_val
        if isinstance(dt_val, date):
            today = date.today()
            if dt_val == today:
                return "今天"
            elif dt_val == today:
                return "今天"
            elif (dt_val - today).days == 1:
                return "明天"
            elif (today - dt_val).days == 1:
                return "昨天"
            else:
                weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][dt_val.weekday()]
                return f"{dt_val.month}月{dt_val.day}日 {weekday}"
        return str(dt_val)
    
    @staticmethod
    def get_today_start_end() -> tuple:
        today = date.today()
        start = time(0, 0)
        end = time(23, 59)
        return today, start, end


class TextHelper:
    @staticmethod
    def truncate(text: str, max_length: int = 20) -> str:
        if not text:
            return ""
        if len(text) <= max_length:
            return text
        return text[:max_length - 3] + "..."
    
    @staticmethod
    def format_contact(contact: str) -> str:
        if not contact:
            return "未填写"
        contact = contact.strip()
        if len(contact) == 11 and contact.isdigit():
            return f"{contact[:3]}****{contact[-4:]}"
        return contact
