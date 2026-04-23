import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "study_room.db"

CHECKIN_TIMEOUT_MINUTES = 15

STATES = {
    "AVAILABLE": "available",
    "RESERVED": "reserved",
    "IN_USE": "in_use",
    "LOCKED": "locked",
    "TIMEOUT": "timeout",
}

RESERVATION_STATES = {
    "PENDING": "pending",
    "CHECKED_IN": "checked_in",
    "COMPLETED": "completed",
    "TIMEOUT": "timeout",
    "CANCELLED": "cancelled",
}

COLORS = {
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "success": "#10B981",
    "success_hover": "#059669",
    "warning": "#F59E0B",
    "warning_hover": "#D97706",
    "danger": "#EF4444",
    "danger_hover": "#DC2626",
    "info": "#6366F1",
    "info_hover": "#4F46E5",
    
    "available_bg": "#ECFDF5",
    "available_border": "#10B981",
    "available_text": "#065F46",
    
    "reserved_bg": "#FFFBEB",
    "reserved_border": "#F59E0B",
    "reserved_text": "#92400E",
    
    "in_use_bg": "#DBEAFE",
    "in_use_border": "#3B82F6",
    "in_use_text": "#1E40AF",
    
    "locked_bg": "#F3F4F6",
    "locked_border": "#9CA3AF",
    "locked_text": "#4B5563",
    
    "timeout_bg": "#FEF2F2",
    "timeout_border": "#EF4444",
    "timeout_text": "#991B1B",
    
    "bg_primary": "#FFFFFF",
    "bg_secondary": "#F9FAFB",
    "bg_tertiary": "#F3F4F6",
    "bg_nav": "#1F2937",
    "bg_nav_hover": "#374151",
    
    "text_primary": "#111827",
    "text_secondary": "#6B7280",
    "text_tertiary": "#9CA3AF",
    "text_nav": "#F9FAFB",
    
    "border_color": "#E5E7EB",
    "shadow_light": "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
    "shadow_md": "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
}

WINDOW_SIZE = {
    "width": 1400,
    "height": 900,
    "min_width": 1100,
    "min_height": 700,
}

APP_TITLE = "自习室座位预约与签到管理系统"
