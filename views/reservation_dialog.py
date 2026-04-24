from datetime import datetime, date, time, timedelta
from typing import Optional

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QTimeEdit, QDateEdit,
    QPushButton, QFrame, QWidget, QFormLayout,
    QMessageBox, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt, QDate, QTime, Signal
from PySide6.QtGui import QFont, QColor

from config.settings import COLORS, CHECKIN_TIMEOUT_MINUTES, CARD, TYPOGRAPHY
from database.db_manager import db_manager
from services.seat_service import seat_service, reservation_service
from utils.dialogs import BaseDialog
from utils.toast import Toast
from utils.helpers import DateTimeHelper


class CardFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CardContainer")
        self.setStyleSheet(f"""
            #CardContainer {{
                background-color: {COLORS["bg_secondary"]};
                border-radius: {CARD["radius"]}px;
                border: 1px solid {COLORS["border_color"]};
            }}
        """)


class SectionTitle(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_lg"]}px;
            font-weight: 700;
            color: {COLORS["text_primary"]};
            padding: 0px;
        """)


class ReservationDialog(BaseDialog):
    def __init__(self, parent=None, seat_id: int = 0, reservation_date: date = None):
        super().__init__(parent, "预约座位")
        self._seat_id = seat_id
        self._reservation_date = reservation_date or date.today()
        self._seat = db_manager.get_seat_by_id(seat_id)
        
        self.setMinimumWidth(520)
        self.setMaximumWidth(600)
        self._init_form()
        self._load_defaults()
        self.set_positive_button("确认预约")
        self.set_negative_button("取消")
    
    def _init_form(self):
        layout = self.get_content_layout()
        
        if self._seat:
            seat_info_card = CardFrame()
            seat_info_layout = QVBoxLayout(seat_info_card)
            seat_info_layout.setContentsMargins(16, 14, 16, 14)
            seat_info_layout.setSpacing(8)
            
            seat_info_header = QHBoxLayout()
            seat_info_icon = QLabel("🪑")
            seat_info_icon.setStyleSheet("font-size: 20px;")
            seat_info_header.addWidget(seat_info_icon)
            
            seat_info_title = SectionTitle("预约座位信息")
            seat_info_header.addWidget(seat_info_title)
            seat_info_header.addStretch()
            seat_info_layout.addLayout(seat_info_header)
            
            seat_detail = QHBoxLayout()
            seat_detail.setSpacing(20)
            
            seat_number_section = QVBoxLayout()
            seat_number_label = QLabel("座位编号")
            seat_number_label.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_sm"]}px;
                color: {COLORS["text_secondary"]};
            """)
            seat_number_section.addWidget(seat_number_label)
            
            seat_number_value = QLabel(self._seat.get('seat_number', '未知'))
            seat_number_value.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_xl"]}px;
                font-weight: 700;
                color: {COLORS["primary"]};
            """)
            seat_number_section.addWidget(seat_number_value)
            seat_detail.addLayout(seat_number_section)
            
            seat_zone_section = QVBoxLayout()
            seat_zone_label = QLabel("所在区域")
            seat_zone_label.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_sm"]}px;
                color: {COLORS["text_secondary"]};
            """)
            seat_zone_section.addWidget(seat_zone_label)
            
            seat_zone_value = QLabel(self._seat.get('zone', 'A区'))
            seat_zone_value.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_lg"]}px;
                font-weight: 600;
                color: {COLORS["text_primary"]};
            """)
            seat_zone_section.addWidget(seat_zone_value)
            seat_detail.addLayout(seat_zone_section)
            
            seat_pos_section = QVBoxLayout()
            seat_pos_label = QLabel("位置")
            seat_pos_label.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_sm"]}px;
                color: {COLORS["text_secondary"]};
            """)
            seat_pos_section.addWidget(seat_pos_label)
            
            row = self._seat.get('row_num', 1)
            col = self._seat.get('col_num', 1)
            seat_pos_value = QLabel(f"{row}排{col}座")
            seat_pos_value.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_lg"]}px;
                font-weight: 600;
                color: {COLORS["text_primary"]};
            """)
            seat_pos_section.addWidget(seat_pos_value)
            seat_detail.addLayout(seat_pos_section)
            
            seat_detail.addStretch()
            seat_info_layout.addLayout(seat_detail)
            
            layout.addWidget(seat_info_card)
        
        form_card = CardFrame()
        form_inner_layout = QVBoxLayout(form_card)
        form_inner_layout.setContentsMargins(16, 14, 16, 14)
        form_inner_layout.setSpacing(16)
        
        form_header = QHBoxLayout()
        form_icon = QLabel("📝")
        form_icon.setStyleSheet("font-size: 20px;")
        form_header.addWidget(form_icon)
        
        form_title = SectionTitle("填写预约信息")
        form_header.addWidget(form_title)
        form_header.addStretch()
        form_inner_layout.addLayout(form_header)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(20)
        form_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        form_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        
        name_label = QLabel("预约人姓名：")
        name_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_base"]}px;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
        """)
        
        name_input_layout = QVBoxLayout()
        name_input_layout.setSpacing(4)
        
        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("请输入预约人姓名（必填）")
        self._name_edit.setMinimumWidth(280)
        self._name_edit.setMinimumHeight(40)
        name_input_layout.addWidget(self._name_edit)
        
        name_hint = QLabel("请输入真实姓名，便于签到核对")
        name_hint.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_xs"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        name_input_layout.addWidget(name_hint)
        
        form_layout.addRow(name_label, name_input_layout)
        
        contact_label = QLabel("联系方式：")
        contact_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_base"]}px;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
        """)
        
        contact_input_layout = QVBoxLayout()
        contact_input_layout.setSpacing(4)
        
        self._contact_edit = QLineEdit()
        self._contact_edit.setPlaceholderText("手机号或学号（选填）")
        self._contact_edit.setMinimumWidth(280)
        self._contact_edit.setMinimumHeight(40)
        contact_input_layout.addWidget(self._contact_edit)
        
        contact_hint = QLabel("可选，便于联系预约人")
        contact_hint.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_xs"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        contact_input_layout.addWidget(contact_hint)
        
        form_layout.addRow(contact_label, contact_input_layout)
        
        date_label = QLabel("预约日期：")
        date_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_base"]}px;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
        """)
        
        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setMinimumDate(QDate.currentDate())
        self._date_edit.setDisplayFormat("yyyy-MM-dd")
        self._date_edit.dateChanged.connect(self._on_date_changed)
        self._date_edit.setMinimumWidth(280)
        self._date_edit.setMinimumHeight(40)
        form_layout.addRow(date_label, self._date_edit)
        
        time_label = QLabel("预约时段：")
        time_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_base"]}px;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
        """)
        
        time_widget = QWidget()
        time_layout = QVBoxLayout(time_widget)
        time_layout.setContentsMargins(0, 0, 0, 0)
        time_layout.setSpacing(8)
        
        time_row = QHBoxLayout()
        time_row.setSpacing(12)
        
        self._start_edit = QTimeEdit()
        self._start_edit.setDisplayFormat("HH:mm")
        self._start_edit.timeChanged.connect(self._on_time_changed)
        self._start_edit.setMinimumWidth(100)
        self._start_edit.setMinimumHeight(40)
        
        time_to = QLabel("至")
        time_to.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_lg"]}px;
            color: {COLORS["text_primary"]};
            font-weight: 600;
        """)
        time_to.setAlignment(Qt.AlignCenter)
        
        self._end_edit = QTimeEdit()
        self._end_edit.setDisplayFormat("HH:mm")
        self._end_edit.timeChanged.connect(self._on_time_changed)
        self._end_edit.setMinimumWidth(100)
        self._end_edit.setMinimumHeight(40)
        
        time_row.addWidget(self._start_edit)
        time_row.addWidget(time_to)
        time_row.addWidget(self._end_edit)
        time_row.addStretch()
        
        time_layout.addLayout(time_row)
        
        time_hint = QLabel(f"⏰ 提示：签到超时时间为预约开始后 {CHECKIN_TIMEOUT_MINUTES} 分钟")
        time_hint.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["warning"]};
            padding: 8px 12px;
            background-color: {COLORS["warning_lighter"]};
            border-radius: 6px;
            border: 1px solid {COLORS["warning_light"]};
        """)
        time_layout.addWidget(time_hint)
        
        form_layout.addRow(time_label, time_widget)
        
        notes_label = QLabel("备注：")
        notes_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_base"]}px;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
        """)
        
        notes_input_layout = QVBoxLayout()
        notes_input_layout.setSpacing(4)
        
        self._notes_edit = QTextEdit()
        self._notes_edit.setPlaceholderText("选填，可填写预约原因等信息")
        self._notes_edit.setMaximumHeight(80)
        self._notes_edit.setMinimumHeight(60)
        notes_input_layout.addWidget(self._notes_edit)
        
        notes_hint = QLabel("最多输入200个字符")
        notes_hint.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_xs"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        notes_input_layout.addWidget(notes_hint)
        
        form_layout.addRow(notes_label, notes_input_layout)
        
        form_inner_layout.addLayout(form_layout)
        layout.addWidget(form_card)
        
        self._error_label = QLabel("")
        self._error_label.setStyleSheet(f"""
            color: {COLORS["danger"]};
            font-size: {TYPOGRAPHY["font_size_base"]}px;
            font-weight: 500;
            padding: 12px 16px;
            background-color: {COLORS["danger_lighter"]};
            border-radius: 8px;
            border: 1px solid {COLORS["danger_light"]};
        """)
        self._error_label.setVisible(False)
        layout.addWidget(self._error_label)
    
    def _load_defaults(self):
        self._date_edit.setDate(QDate(self._reservation_date.year, 
                                       self._reservation_date.month, 
                                       self._reservation_date.day))
        
        now = datetime.now()
        current_hour = now.hour
        current_minute = now.minute
        
        start_hour = max(8, current_hour)
        if self._reservation_date == date.today():
            if current_hour < 8:
                start_hour = 8
            elif current_minute > 0:
                start_hour = current_hour + 1
        
        end_hour = min(start_hour + 2, 22)
        
        self._start_edit.setTime(QTime(start_hour, 0))
        self._end_edit.setTime(QTime(end_hour, 0))
    
    def _on_date_changed(self, new_date: QDate):
        self._reservation_date = new_date.toPython()
    
    def _on_time_changed(self):
        start = self._start_edit.time()
        end = self._end_edit.time()
        
        if end <= start:
            new_end = start.addSecs(3600)
            if new_end.hour() <= 22:
                self._end_edit.setTime(new_end)
    
    def _show_error(self, message: str):
        self._error_label.setText(f"⚠ {message}")
        self._error_label.setVisible(True)
    
    def _hide_error(self):
        self._error_label.setVisible(False)
    
    def _validate_form(self) -> bool:
        self._hide_error()
        
        name = self._name_edit.text().strip()
        if not name:
            self._show_error("请输入预约人姓名")
            self._name_edit.setFocus()
            return False
        
        if len(name) > 50:
            self._show_error("姓名长度不能超过50个字符")
            self._name_edit.setFocus()
            return False
        
        start_qtime = self._start_edit.time()
        end_qtime = self._end_edit.time()
        
        start_time = time(start_qtime.hour(), start_qtime.minute())
        end_time = time(end_qtime.hour(), end_qtime.minute())
        
        if end_time <= start_time:
            self._show_error("结束时间必须晚于开始时间")
            return False
        
        if start_time < time(8, 0) or end_time > time(22, 0):
            self._show_error("预约时间仅限 08:00 - 22:00 之间")
            return False
        
        if (datetime.combine(self._reservation_date, end_time) - 
            datetime.combine(self._reservation_date, start_time)).total_seconds() > 12 * 3600:
            self._show_error("单次预约时长不能超过12小时")
            return False
        
        contact = self._contact_edit.text().strip()
        if len(contact) > 50:
            self._show_error("联系方式长度不能超过50个字符")
            self._contact_edit.setFocus()
            return False
        
        notes = self._notes_edit.toPlainText().strip()
        if len(notes) > 200:
            self._show_error("备注长度不能超过200个字符")
            self._notes_edit.setFocus()
            return False
        
        seat_ok, seat_msg = seat_service.can_reserve_seat(
            self._seat_id, self._reservation_date, start_time, end_time
        )
        if not seat_ok:
            self._show_error(seat_msg)
            return False
        
        user_ok, user_msg = seat_service.can_user_reserve(
            name, contact, self._reservation_date, start_time, end_time
        )
        if not user_ok:
            self._show_error(user_msg)
            return False
        
        return True
    
    def accept(self):
        if not self._validate_form():
            return
        
        name = self._name_edit.text().strip()
        contact = self._contact_edit.text().strip()
        notes = self._notes_edit.toPlainText().strip()
        
        start_qtime = self._start_edit.time()
        end_qtime = self._end_edit.time()
        
        start_time = time(start_qtime.hour(), start_qtime.minute())
        end_time = time(end_qtime.hour(), end_qtime.minute())
        
        success, message, res_id = reservation_service.create_reservation(
            self._seat_id, name, contact,
            self._reservation_date, start_time, end_time,
            notes if notes else None
        )
        
        if success:
            super().accept()
        else:
            self._show_error(message)
