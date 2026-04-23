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
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "primary_light": "#DBEAFE",
    "primary_lighter": "#EFF6FF",
    
    "success": "#059669",
    "success_hover": "#047857",
    "success_light": "#D1FAE5",
    "success_lighter": "#ECFDF5",
    
    "warning": "#D97706",
    "warning_hover": "#B45309",
    "warning_light": "#FDE68A",
    "warning_lighter": "#FFFBEB",
    
    "danger": "#DC2626",
    "danger_hover": "#B91C1C",
    "danger_light": "#FECACA",
    "danger_lighter": "#FEF2F2",
    
    "info": "#4F46E5",
    "info_hover": "#4338CA",
    "info_light": "#C7D2FE",
    "info_lighter": "#EEF2FF",
    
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
    "bg_secondary": "#F8FAFC",
    "bg_tertiary": "#F1F5F9",
    "bg_hover": "#E2E8F0",
    "bg_nav": "#1E293B",
    "bg_nav_hover": "#334155",
    "bg_nav_active": "#1E293B",
    
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_tertiary": "#94A3B8",
    "text_nav": "#F8FAFC",
    "text_nav_secondary": "#94A3B8",
    
    "border_color": "#E2E8F0",
    "border_color_light": "#F1F5F9",
    "border_focus": "#3B82F6",
    
    "shadow_xs": "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
    "shadow_sm": "0 1px 3px 0 rgba(0, 0, 0, 0.08), 0 1px 2px -1px rgba(0, 0, 0, 0.06)",
    "shadow_md": "0 4px 6px -1px rgba(0, 0, 0, 0.08), 0 2px 4px -2px rgba(0, 0, 0, 0.06)",
    "shadow_lg": "0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -4px rgba(0, 0, 0, 0.06)",
    
    "radius_xs": "4px",
    "radius_sm": "6px",
    "radius_md": "8px",
    "radius_lg": "12px",
    "radius_xl": "16px",
    "radius_2xl": "20px",
}

SPACING = {
    "xs": 4,
    "sm": 8,
    "md": 12,
    "lg": 16,
    "xl": 20,
    "2xl": 24,
    "3xl": 32,
    "4xl": 40,
}

TYPOGRAPHY = {
    "font_family": '"Microsoft YaHei", "Segoe UI", "PingFang SC", "Hiragino Sans GB", sans-serif',
    "font_size_xs": 11,
    "font_size_sm": 12,
    "font_size_md": 13,
    "font_size_base": 14,
    "font_size_lg": 15,
    "font_size_xl": 16,
    "font_size_2xl": 18,
    "font_size_3xl": 20,
    "font_size_4xl": 24,
    "font_size_5xl": 32,
}

WINDOW_SIZE = {
    "width": 1440,
    "height": 900,
    "min_width": 1200,
    "min_height": 720,
}

CARD = {
    "padding": 20,
    "padding_small": 16,
    "radius": 12,
    "border_width": 1,
}

BUTTON = {
    "padding_x": 16,
    "padding_y": 10,
    "padding_x_small": 12,
    "padding_y_small": 7,
    "radius": 8,
    "radius_small": 6,
}

INPUT = {
    "padding_x": 14,
    "padding_y": 10,
    "radius": 8,
    "border_width": 1,
}

APP_TITLE = "自习室座位预约与签到管理系统"
