from config.settings import COLORS

MAIN_STYLE = f"""
QMainWindow {{
    background-color: {COLORS["bg_secondary"]};
}}

/* --- 通用样式 --- */
QWidget {{
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 14px;
    color: {COLORS["text_primary"]};
}}

/* --- 滚动条样式 --- */
QScrollBar:vertical {{
    background-color: {COLORS["bg_tertiary"]};
    width: 10px;
    border-radius: 5px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLORS["text_tertiary"]};
    min-height: 30px;
    border-radius: 5px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLORS["text_secondary"]};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    background-color: {COLORS["bg_tertiary"]};
    height: 10px;
    border-radius: 5px;
    margin: 0px;
}}

QScrollBar::handle:horizontal {{
    background-color: {COLORS["text_tertiary"]};
    min-width: 30px;
    border-radius: 5px;
}}

QScrollBar::handle:horizontal:hover {{
    background-color: {COLORS["text_secondary"]};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}

/* --- 左侧导航栏 --- */
#NavPanel {{
    background-color: {COLORS["bg_nav"]};
}}

#NavButton {{
    color: {COLORS["text_nav"]};
    background-color: transparent;
    border: none;
    border-left: 4px solid transparent;
    text-align: left;
    padding: 14px 20px;
    font-size: 15px;
}}

#NavButton:hover {{
    background-color: {COLORS["bg_nav_hover"]};
}}

#NavButton:checked {{
    background-color: {COLORS["bg_nav_hover"]};
    border-left: 4px solid {COLORS["primary"]};
    color: {COLORS["primary"]};
    font-weight: bold;
}}

#LogoLabel {{
    color: {COLORS["text_nav"]};
    font-size: 18px;
    font-weight: bold;
    padding: 24px 20px;
}}

#VersionLabel {{
    color: {COLORS["text_tertiary"]};
    font-size: 12px;
    padding: 10px 20px;
}}

/* --- 顶部栏 --- */
#TopPanel {{
    background-color: {COLORS["bg_primary"]};
    border-bottom: 1px solid {COLORS["border_color"]};
}}

#TitleLabel {{
    font-size: 20px;
    font-weight: bold;
    color: {COLORS["text_primary"]};
}}

#DateTimeLabel {{
    font-size: 14px;
    color: {COLORS["text_secondary"]};
}}

/* --- 内容区域 --- */
#ContentContainer {{
    background-color: {COLORS["bg_secondary"]};
}}

/* --- 卡片样式 --- */
#CardWidget {{
    background-color: {COLORS["bg_primary"]};
    border-radius: 12px;
    border: 1px solid {COLORS["border_color"]};
}}

#StatCard {{
    background-color: {COLORS["bg_primary"]};
    border-radius: 12px;
    border: 1px solid {COLORS["border_color"]};
}}

/* --- 按钮样式 --- */
QPushButton {{
    padding: 10px 20px;
    border-radius: 8px;
    border: none;
    font-weight: 500;
    font-size: 14px;
    min-height: 20px;
}}

#PrimaryBtn {{
    background-color: {COLORS["primary"]};
    color: white;
}}

#PrimaryBtn:hover {{
    background-color: {COLORS["primary_hover"]};
}}

#SuccessBtn {{
    background-color: {COLORS["success"]};
    color: white;
}}

#SuccessBtn:hover {{
    background-color: {COLORS["success_hover"]};
}}

#WarningBtn {{
    background-color: {COLORS["warning"]};
    color: white;
}}

#WarningBtn:hover {{
    background-color: {COLORS["warning_hover"]};
}}

#DangerBtn {{
    background-color: {COLORS["danger"]};
    color: white;
}}

#DangerBtn:hover {{
    background-color: {COLORS["danger_hover"]};
}}

#SecondaryBtn {{
    background-color: {COLORS["bg_tertiary"]};
    color: {COLORS["text_secondary"]};
    border: 1px solid {COLORS["border_color"]};
}}

#SecondaryBtn:hover {{
    background-color: {COLORS["border_color"]};
}}

#SmallBtn {{
    padding: 6px 14px;
    min-height: 16px;
    font-size: 13px;
}}

/* --- 输入框样式 --- */
QLineEdit, QTextEdit {{
    padding: 10px 14px;
    border: 1px solid {COLORS["border_color"]};
    border-radius: 8px;
    background-color: {COLORS["bg_primary"]};
    font-size: 14px;
}}

QLineEdit:focus, QTextEdit:focus {{
    border: 2px solid {COLORS["primary"]};
    outline: none;
}}

QLineEdit:disabled, QTextEdit:disabled {{
    background-color: {COLORS["bg_tertiary"]};
    color: {COLORS["text_tertiary"]};
}}

/* --- 下拉框样式 --- */
QComboBox {{
    padding: 10px 14px;
    border: 1px solid {COLORS["border_color"]};
    border-radius: 8px;
    background-color: {COLORS["bg_primary"]};
    font-size: 14px;
    min-width: 120px;
}}

QComboBox:focus {{
    border: 2px solid {COLORS["primary"]};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 10px;
}}

QComboBox QAbstractItemView {{
    border: 1px solid {COLORS["border_color"]};
    border-radius: 8px;
    background-color: {COLORS["bg_primary"]};
    selection-background-color: {COLORS["primary"]};
    selection-color: white;
    outline: none;
}}

QComboBox QAbstractItemView::item {{
    padding: 10px;
}}

/* --- 日期时间选择器 --- */
QDateEdit, QTimeEdit, QDateTimeEdit {{
    padding: 10px 14px;
    border: 1px solid {COLORS["border_color"]};
    border-radius: 8px;
    background-color: {COLORS["bg_primary"]};
    font-size: 14px;
    min-width: 100px;
}}

QDateEdit:focus, QTimeEdit:focus, QDateTimeEdit:focus {{
    border: 2px solid {COLORS["primary"]};
}}

QDateEdit::drop-down, QTimeEdit::drop-down, QDateTimeEdit::drop-down {{
    border: none;
    padding-right: 8px;
}}

/* --- 表格样式 --- */
QTableWidget {{
    background-color: {COLORS["bg_primary"]};
    border: 1px solid {COLORS["border_color"]};
    border-radius: 8px;
    gridline-color: {COLORS["border_color"]};
    selection-background-color: {COLORS["primary"]};
    selection-color: white;
    outline: none;
}}

QTableWidget::item {{
    padding: 12px 8px;
    border-bottom: 1px solid {COLORS["border_color"]};
}}

QTableWidget::item:selected {{
    background-color: {COLORS["primary"]};
    color: white;
}}

QHeaderView::section {{
    background-color: {COLORS["bg_tertiary"]};
    color: {COLORS["text_primary"]};
    padding: 14px 10px;
    border: none;
    border-bottom: 1px solid {COLORS["border_color"]};
    font-weight: bold;
    text-align: left;
}}

QTableWidget QTableCornerButton::section {{
    background-color: {COLORS["bg_tertiary"]};
    border: none;
}}

/* --- 对话框样式 --- */
QDialog {{
    background-color: {COLORS["bg_primary"]};
    border-radius: 12px;
}}

#DialogTitle {{
    font-size: 18px;
    font-weight: bold;
    color: {COLORS["text_primary"]};
}}

/* --- 分组框 --- */
QGroupBox {{
    border: 1px solid {COLORS["border_color"]};
    border-radius: 8px;
    margin-top: 16px;
    padding-top: 16px;
    font-weight: bold;
    color: {COLORS["text_primary"]};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 16px;
    padding: 0 8px;
    background-color: {COLORS["bg_primary"]};
}}

/* --- 标签样式 --- */
#SectionTitle {{
    font-size: 16px;
    font-weight: bold;
    color: {COLORS["text_primary"]};
}}

#StatValue {{
    font-size: 28px;
    font-weight: bold;
}}

#StatLabel {{
    font-size: 14px;
    color: {COLORS["text_secondary"]};
}}

#StatusBadge {{
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
    font-weight: 500;
}}

#SeatCard {{
    border-radius: 10px;
    border: 2px solid;
}}

#SeatNumber {{
    font-size: 16px;
    font-weight: bold;
}}

#SeatStatus {{
    font-size: 12px;
    font-weight: 500;
}}

/* --- 提示框样式 --- */
#ToastWidget {{
    background-color: {COLORS["text_primary"]};
    color: white;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
}}
"""

def get_seat_card_style(state):
    from config.settings import COLORS, STATES
    
    style_map = {
        STATES["AVAILABLE"]: {
            "bg": COLORS["available_bg"],
            "border": COLORS["available_border"],
            "text": COLORS["available_text"],
        },
        STATES["RESERVED"]: {
            "bg": COLORS["reserved_bg"],
            "border": COLORS["reserved_border"],
            "text": COLORS["reserved_text"],
        },
        STATES["IN_USE"]: {
            "bg": COLORS["in_use_bg"],
            "border": COLORS["in_use_border"],
            "text": COLORS["in_use_text"],
        },
        STATES["LOCKED"]: {
            "bg": COLORS["locked_bg"],
            "border": COLORS["locked_border"],
            "text": COLORS["locked_text"],
        },
        STATES["TIMEOUT"]: {
            "bg": COLORS["timeout_bg"],
            "border": COLORS["timeout_border"],
            "text": COLORS["timeout_text"],
        },
    }
    
    colors = style_map.get(state, style_map[STATES["AVAILABLE"]])
    
    return f"""
#SeatCard {{
    background-color: {colors["bg"]};
    border-color: {colors["border"]};
}}
#SeatNumber {{
    color: {colors["text"]};
}}
#SeatStatus {{
    color: {colors["text"]};
}}
"""

def get_status_badge_style(state):
    from config.settings import COLORS, RESERVATION_STATES
    
    style_map = {
        RESERVATION_STATES["PENDING"]: {
            "bg": COLORS["reserved_bg"],
            "text": COLORS["reserved_text"],
        },
        RESERVATION_STATES["CHECKED_IN"]: {
            "bg": COLORS["in_use_bg"],
            "text": COLORS["in_use_text"],
        },
        RESERVATION_STATES["COMPLETED"]: {
            "bg": COLORS["available_bg"],
            "text": COLORS["available_text"],
        },
        RESERVATION_STATES["TIMEOUT"]: {
            "bg": COLORS["timeout_bg"],
            "text": COLORS["timeout_text"],
        },
        RESERVATION_STATES["CANCELLED"]: {
            "bg": COLORS["locked_bg"],
            "text": COLORS["locked_text"],
        },
    }
    
    colors = style_map.get(state, style_map[RESERVATION_STATES["COMPLETED"]])
    
    return f"""
#StatusBadge {{
    background-color: {colors["bg"]};
    color: {colors["text"]};
}}
"""
