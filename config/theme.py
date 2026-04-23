from config.settings import COLORS, TYPOGRAPHY, CARD, BUTTON, INPUT

MAIN_STYLE = f"""
QMainWindow {{
    background-color: {COLORS["bg_secondary"]};
}}

/* --- 全局样式 --- */
QWidget {{
    font-family: {TYPOGRAPHY["font_family"]};
    font-size: {TYPOGRAPHY["font_size_base"]}px;
    color: {COLORS["text_primary"]};
}}

/* --- 滚动条样式 --- */
QScrollBar:vertical {{
    background-color: transparent;
    width: 10px;
    border-radius: 5px;
    margin: 4px 2px 4px 2px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLORS["text_tertiary"]};
    min-height: 40px;
    border-radius: 5px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLORS["text_secondary"]};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    background-color: transparent;
    height: 10px;
    border-radius: 5px;
    margin: 2px 4px 2px 4px;
}}

QScrollBar::handle:horizontal {{
    background-color: {COLORS["text_tertiary"]};
    min-width: 40px;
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
    border-right: none;
}}

#NavButton {{
    color: {COLORS["text_nav_secondary"]};
    background-color: transparent;
    border: none;
    border-left: 4px solid transparent;
    text-align: left;
    padding: 14px 20px;
    font-size: {TYPOGRAPHY["font_size_lg"]}px;
    border-radius: 0px;
}}

#NavButton:hover {{
    background-color: {COLORS["bg_nav_hover"]};
    color: {COLORS["text_nav"]};
}}

#NavButton:checked {{
    background-color: {COLORS["bg_nav_hover"]};
    border-left: 4px solid {COLORS["primary"]};
    color: {COLORS["primary_light"]};
    font-weight: 600;
}}

#LogoLabel {{
    color: {COLORS["text_nav"]};
    font-size: {TYPOGRAPHY["font_size_2xl"]}px;
    font-weight: 700;
    padding: 28px 20px 20px 20px;
    letter-spacing: 1px;
}}

#VersionLabel {{
    color: {COLORS["text_tertiary"]};
    font-size: {TYPOGRAPHY["font_size_xs"]}px;
    padding: 12px 20px;
}}

/* --- 顶部栏 --- */
#TopPanel {{
    background-color: {COLORS["bg_primary"]};
    border-bottom: 1px solid {COLORS["border_color"]};
}}

#TitleLabel {{
    font-size: {TYPOGRAPHY["font_size_3xl"]}px;
    font-weight: 700;
    color: {COLORS["text_primary"]};
    letter-spacing: 0.5px;
}}

#DateTimeLabel {{
    font-size: {TYPOGRAPHY["font_size_md"]}px;
    color: {COLORS["text_secondary"]};
    font-weight: 500;
}}

/* --- 内容区域 --- */
#ContentContainer {{
    background-color: {COLORS["bg_secondary"]};
    border: none;
}}

/* --- 卡片容器样式 --- */
#CardContainer {{
    background-color: {COLORS["bg_primary"]};
    border-radius: {CARD["radius"]}px;
    border: 1px solid {COLORS["border_color"]};
}}

/* --- 统计卡片 --- */
#StatCard {{
    background-color: {COLORS["bg_primary"]};
    border-radius: {CARD["radius"]}px;
    border: 1px solid {COLORS["border_color"]};
}}

/* --- 按钮样式 --- */
QPushButton {{
    padding: {BUTTON["padding_y"]}px {BUTTON["padding_x"]}px;
    border-radius: {BUTTON["radius"]}px;
    border: none;
    font-weight: 500;
    font-size: {TYPOGRAPHY["font_size_base"]}px;
    min-height: 20px;
}}

QPushButton:hover {{
    cursor: pointer;
}}

#PrimaryBtn {{
    background-color: {COLORS["primary"]};
    color: white;
}}

#PrimaryBtn:hover {{
    background-color: {COLORS["primary_hover"]};
}}

#PrimaryBtn:pressed {{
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
    background-color: {COLORS["bg_hover"]};
    color: {COLORS["text_primary"]};
}}

#SmallBtn {{
    padding: {BUTTON["padding_y_small"]}px {BUTTON["padding_x_small"]}px;
    min-height: 16px;
    font-size: {TYPOGRAPHY["font_size_sm"]}px;
    border-radius: {BUTTON["radius_small"]}px;
}}

#SmallBtn#PrimaryBtn {{
    background-color: {COLORS["primary"]};
    color: white;
}}

#SmallBtn#SuccessBtn {{
    background-color: {COLORS["success"]};
    color: white;
}}

#SmallBtn#WarningBtn {{
    background-color: {COLORS["warning"]};
    color: white;
}}

#SmallBtn#DangerBtn {{
    background-color: {COLORS["danger"]};
    color: white;
}}

#SmallBtn#SecondaryBtn {{
    background-color: {COLORS["bg_tertiary"]};
    color: {COLORS["text_secondary"]};
}}

/* --- 输入框样式 --- */
QLineEdit, QTextEdit {{
    padding: {INPUT["padding_y"]}px {INPUT["padding_x"]}px;
    border: 1px solid {COLORS["border_color"]};
    border-radius: {INPUT["radius"]}px;
    background-color: {COLORS["bg_primary"]};
    font-size: {TYPOGRAPHY["font_size_base"]}px;
    selection-background-color: {COLORS["primary_light"]};
    selection-color: {COLORS["text_primary"]};
}}

QLineEdit:focus, QTextEdit:focus {{
    border: 2px solid {COLORS["border_focus"]};
    outline: none;
}}

QLineEdit:disabled, QTextEdit:disabled {{
    background-color: {COLORS["bg_tertiary"]};
    color: {COLORS["text_tertiary"]};
}}

QLineEdit::placeholder, QTextEdit::placeholder {{
    color: {COLORS["text_tertiary"]};
}}

/* --- 下拉框样式 --- */
QComboBox {{
    padding: {INPUT["padding_y"]}px {INPUT["padding_x"]}px;
    border: 1px solid {COLORS["border_color"]};
    border-radius: {INPUT["radius"]}px;
    background-color: {COLORS["bg_primary"]};
    font-size: {TYPOGRAPHY["font_size_base"]}px;
    min-width: 100px;
}}

QComboBox:focus {{
    border: 2px solid {COLORS["border_focus"]};
}}

QComboBox:disabled {{
    background-color: {COLORS["bg_tertiary"]};
    color: {COLORS["text_tertiary"]};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 12px;
    width: 20px;
}}

QComboBox QAbstractItemView {{
    border: 1px solid {COLORS["border_color"]};
    border-radius: {INPUT["radius"]}px;
    background-color: {COLORS["bg_primary"]};
    selection-background-color: {COLORS["primary_lighter"]};
    selection-color: {COLORS["primary"]};
    outline: none;
    padding: 4px;
}}

QComboBox QAbstractItemView::item {{
    padding: 10px 14px;
    border-radius: 4px;
    min-height: 20px;
}}

QComboBox QAbstractItemView::item:hover {{
    background-color: {COLORS["bg_tertiary"]};
}}

QComboBox QAbstractItemView::item:selected {{
    background-color: {COLORS["primary_lighter"]};
    color: {COLORS["primary"]};
}}

/* --- 日期时间选择器 --- */
QDateEdit, QTimeEdit, QDateTimeEdit {{
    padding: {INPUT["padding_y"]}px {INPUT["padding_x"]}px;
    border: 1px solid {COLORS["border_color"]};
    border-radius: {INPUT["radius"]}px;
    background-color: {COLORS["bg_primary"]};
    font-size: {TYPOGRAPHY["font_size_base"]}px;
    min-width: 100px;
}}

QDateEdit:focus, QTimeEdit:focus, QDateTimeEdit:focus {{
    border: 2px solid {COLORS["border_focus"]};
}}

QDateEdit::drop-down, QTimeEdit::drop-down, QDateTimeEdit::drop-down {{
    border: none;
    padding-right: 10px;
    width: 24px;
}}

QDateEdit::up-button, QTimeEdit::up-button,
QDateEdit::down-button, QTimeEdit::down-button {{
    width: 20px;
    border: none;
    background-color: transparent;
}}

/* --- 日历弹窗 --- */
QCalendarWidget {{
    background-color: {COLORS["bg_primary"]};
    border: 1px solid {COLORS["border_color"]};
    border-radius: 8px;
}}

QCalendarWidget QWidget {{
    alternate-background-color: {COLORS["bg_secondary"]};
}}

QCalendarWidget QTableView {{
    selection-background-color: {COLORS["primary"]};
    selection-color: white;
    background-color: {COLORS["bg_primary"]};
    gridline-color: {COLORS["border_color_light"]};
}}

QCalendarWidget QTableView::item:hover {{
    background-color: {COLORS["primary_lighter"]};
    color: {COLORS["primary"]};
}}

QCalendarWidget QToolButton {{
    background-color: {COLORS["bg_primary"]};
    border: none;
    border-radius: 4px;
    padding: 6px;
}}

QCalendarWidget QToolButton:hover {{
    background-color: {COLORS["bg_tertiary"]};
}}

/* --- 表格样式 --- */
QTableWidget {{
    background-color: {COLORS["bg_primary"]};
    border: 1px solid {COLORS["border_color"]};
    border-radius: {CARD["radius"]}px;
    gridline-color: {COLORS["border_color_light"]};
    selection-background-color: {COLORS["primary_lighter"]};
    selection-color: {COLORS["text_primary"]};
    outline: none;
}}

QTableWidget::item {{
    padding: 12px 8px;
    border-bottom: 1px solid {COLORS["border_color_light"]};
}}

QTableWidget::item:selected {{
    background-color: {COLORS["primary_lighter"]};
    color: {COLORS["text_primary"]};
}}

QTableWidget::item:hover {{
    background-color: {COLORS["bg_tertiary"]};
}}

QHeaderView::section {{
    background-color: {COLORS["bg_secondary"]};
    color: {COLORS["text_secondary"]};
    padding: 14px 12px;
    border: none;
    border-bottom: 1px solid {COLORS["border_color"]};
    font-weight: 600;
    text-align: left;
    font-size: {TYPOGRAPHY["font_size_sm"]}px;
    text-transform: none;
}}

QHeaderView::section:hover {{
    background-color: {COLORS["bg_tertiary"]};
}}

QTableWidget QTableCornerButton::section {{
    background-color: {COLORS["bg_secondary"]};
    border: none;
    border-bottom: 1px solid {COLORS["border_color"]};
}}

/* --- 对话框样式 --- */
QDialog {{
    background-color: {COLORS["bg_secondary"]};
}}

#DialogTitle {{
    font-size: {TYPOGRAPHY["font_size_2xl"]}px;
    font-weight: 700;
    color: {COLORS["text_primary"]};
}}

/* --- 标签页样式 --- */
QTabWidget::pane {{
    border: 1px solid {COLORS["border_color"]};
    border-radius: {CARD["radius"]}px;
    background-color: {COLORS["bg_primary"]};
    padding: 0px;
    margin-top: 0px;
}}

QTabBar::tab {{
    background-color: {COLORS["bg_tertiary"]};
    color: {COLORS["text_secondary"]};
    padding: 12px 24px;
    border-top-left-radius: {INPUT["radius"]}px;
    border-top-right-radius: {INPUT["radius"]}px;
    margin-right: 4px;
    font-size: {TYPOGRAPHY["font_size_base"]}px;
    font-weight: 500;
    min-height: 20px;
}}

QTabBar::tab:selected {{
    background-color: {COLORS["bg_primary"]};
    color: {COLORS["primary"]};
    font-weight: 600;
    border: 1px solid {COLORS["border_color"]};
    border-bottom: none;
}}

QTabBar::tab:hover:!selected {{
    background-color: {COLORS["bg_hover"]};
    color: {COLORS["text_primary"]};
}}

/* --- 分组框样式 --- */
QGroupBox {{
    border: 1px solid {COLORS["border_color"]};
    border-radius: {CARD["radius"]}px;
    margin-top: 12px;
    padding-top: 20px;
    font-weight: 600;
    font-size: {TYPOGRAPHY["font_size_lg"]}px;
    color: {COLORS["text_primary"]};
    background-color: {COLORS["bg_primary"]};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 20px;
    padding: 0 12px;
    background-color: {COLORS["bg_primary"]};
    color: {COLORS["text_primary"]};
}}

/* --- 标签样式 --- */
#SectionTitle {{
    font-size: {TYPOGRAPHY["font_size_xl"]}px;
    font-weight: 700;
    color: {COLORS["text_primary"]};
}}

#StatValue {{
    font-size: {TYPOGRAPHY["font_size_5xl"]}px;
    font-weight: 700;
    letter-spacing: -1px;
}}

#StatLabel {{
    font-size: {TYPOGRAPHY["font_size_sm"]}px;
    color: {COLORS["text_secondary"]};
    font-weight: 500;
}}

#StatusBadge {{
    border-radius: 14px;
    padding: 4px 12px;
    font-size: {TYPOGRAPHY["font_size_sm"]}px;
    font-weight: 600;
}}

#SeatCard {{
    border-radius: 12px;
    border: 2px solid;
}}

#SeatNumber {{
    font-size: {TYPOGRAPHY["font_size_xl"]}px;
    font-weight: 700;
    letter-spacing: 0.5px;
}}

#SeatStatus {{
    font-size: {TYPOGRAPHY["font_size_sm"]}px;
    font-weight: 600;
}}

/* --- 提示框样式 --- */
#ToastWidget {{
    background-color: {COLORS["text_primary"]};
    color: white;
    border-radius: {INPUT["radius"]}px;
    padding: 14px 28px;
    font-size: {TYPOGRAPHY["font_size_base"]}px;
    font-weight: 500;
}}

/* --- 复选框和单选框 --- */
QCheckBox {{
    spacing: 10px;
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 2px solid {COLORS["border_color"]};
    border-radius: 4px;
    background-color: {COLORS["bg_primary"]};
}}

QCheckBox::indicator:checked {{
    background-color: {COLORS["primary"]};
    border-color: {COLORS["primary"]};
}}

QCheckBox::indicator:hover {{
    border-color: {COLORS["primary"]};
}}

/* --- 微调框 --- */
QSpinBox, QDoubleSpinBox {{
    padding: {INPUT["padding_y"]}px {INPUT["padding_x"]}px;
    border: 1px solid {COLORS["border_color"]};
    border-radius: {INPUT["radius"]}px;
    background-color: {COLORS["bg_primary"]};
    font-size: {TYPOGRAPHY["font_size_base"]}px;
}}

QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 2px solid {COLORS["border_focus"]};
}}

QSpinBox::up-button, QDoubleSpinBox::up-button,
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    width: 24px;
    border: none;
    background-color: transparent;
}}

QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
    background-color: {COLORS["bg_tertiary"]};
}}

/* --- 滑块 --- */
QSlider::groove:horizontal {{
    border: none;
    background-color: {COLORS["bg_tertiary"]};
    height: 6px;
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background-color: {COLORS["primary"]};
    border: none;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}}

QSlider::handle:horizontal:hover {{
    background-color: {COLORS["primary_hover"]};
}}

QSlider::sub-page:horizontal {{
    background-color: {COLORS["primary"]};
    border-radius: 3px;
}}
"""

def get_seat_card_style(state):
    from config.settings import COLORS, STATES
    
    style_map = {
        STATES["AVAILABLE"]: {
            "bg": COLORS["success_lighter"],
            "border": COLORS["success"],
            "text": COLORS["success_hover"],
            "border_width": "2px",
        },
        STATES["RESERVED"]: {
            "bg": COLORS["warning_lighter"],
            "border": COLORS["warning"],
            "text": COLORS["warning_hover"],
            "border_width": "2px",
        },
        STATES["IN_USE"]: {
            "bg": COLORS["primary_lighter"],
            "border": COLORS["primary"],
            "text": COLORS["primary_hover"],
            "border_width": "2px",
        },
        STATES["LOCKED"]: {
            "bg": COLORS["bg_tertiary"],
            "border": COLORS["text_tertiary"],
            "text": COLORS["text_secondary"],
            "border_width": "2px",
        },
        STATES["TIMEOUT"]: {
            "bg": COLORS["danger_lighter"],
            "border": COLORS["danger"],
            "text": COLORS["danger_hover"],
            "border_width": "2px",
        },
    }
    
    colors = style_map.get(state, style_map[STATES["AVAILABLE"]])
    
    return f"""
#SeatCard {{
    background-color: {colors["bg"]};
    border-color: {colors["border"]};
    border-width: {colors["border_width"]};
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
            "bg": COLORS["warning_lighter"],
            "text": COLORS["warning"],
            "border": COLORS["warning_light"],
        },
        RESERVATION_STATES["CHECKED_IN"]: {
            "bg": COLORS["primary_lighter"],
            "text": COLORS["primary"],
            "border": COLORS["primary_light"],
        },
        RESERVATION_STATES["COMPLETED"]: {
            "bg": COLORS["success_lighter"],
            "text": COLORS["success"],
            "border": COLORS["success_light"],
        },
        RESERVATION_STATES["TIMEOUT"]: {
            "bg": COLORS["danger_lighter"],
            "text": COLORS["danger"],
            "border": COLORS["danger_light"],
        },
        RESERVATION_STATES["CANCELLED"]: {
            "bg": COLORS["bg_tertiary"],
            "text": COLORS["text_secondary"],
            "border": COLORS["border_color"],
        },
    }
    
    colors = style_map.get(state, style_map[RESERVATION_STATES["COMPLETED"]])
    
    return f"""
#StatusBadge {{
    background-color: {colors["bg"]};
    color: {colors["text"]};
    border: 1px solid {colors["border"]};
}}
"""
