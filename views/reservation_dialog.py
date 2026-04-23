from datetime import datetime, date, time, timedelta
from typing import Optional

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QTimeEdit, QDateEdit,
    QPushButton, QFrame, QWidget, QFormLayout,
    QMessageBox, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt, QDate, QTime, Signal
from PySide6.QtGui import QFont, QIntValidator

from config.settings import COLORS, CHECKIN_TIMEOUT_MINUTES
from database.db_manager import db_manager
from services.seat_service import seat_service, reservation_service
from utils.dialogs import BaseDialog
from utils.toast import Toast
from utils.helpers import DateTimeHelper


class ReservationDialog(BaseDialog):
    def __init__(self, parent=None, seat_id: int = 0, reservation_date: date = None):
        super().__init__(parent, "预约座位")
        self._seat_id = seat_id
        self._reservation_date = reservation_date or date.today()
        self._seat = db_manager.get_seat_by_id(seat_id)
        
        self.setMinimumWidth(500)
        self._init_form()
        self._load_defaults()
        self.set_positive_button("确认预约")
    
    def _init_form(self):
        layout = self.get_content_layout()
        
        if self._seat:
            seat_info = QLabel(f"预约座位：{self._seat.get('seat_number', '未知')} ({self._seat.get('zone', 'A区')})")
            seat_info.setStyleSheet(f"""
                font-size: 14px;
                color: {COLORS["text_secondary"]};
                padding: 8px 12px;
                background-color: {COLORS["bg_tertiary"]};
                border-radius: 6px;
            """)
            layout.addWidget(seat_info)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(16)
        form_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        name_label = QLabel("预约人姓名：")
        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("请输入姓名")
        form_layout.addRow(name_label, self._name_edit)
        
        contact_label = QLabel("联系方式：")
        self._contact_edit = QLineEdit()
        self._contact_edit.setPlaceholderText("手机号或学号（选填）")
        form_layout.addRow(contact_label, self._contact_edit)
        
        date_label = QLabel("预约日期：")
        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setMinimumDate(QDate.currentDate())
        self._date_edit.setDisplayFormat("yyyy-MM-dd")
        self._date_edit.dateChanged.connect(self._on_date_changed)
        form_layout.addRow(date_label, self._date_edit)
        
        time_label = QLabel("预约时段：")
        time_widget = QWidget()
        time_layout = QHBoxLayout(time_widget)
        time_layout.setContentsMargins(0, 0, 0, 0)
        time_layout.setSpacing(8)
        
        self._start_edit = QTimeEdit()
        self._start_edit.setDisplayFormat("HH:mm")
        self._start_edit.timeChanged.connect(self._on_time_changed)
        
        time_to = QLabel("至")
        time_to.setStyleSheet(f"color: {COLORS['text_secondary']};")
        
        self._end_edit = QTimeEdit()
        self._end_edit.setDisplayFormat("HH:mm")
        self._end_edit.timeChanged.connect(self._on_time_changed)
        
        time_layout.addWidget(self._start_edit)
        time_layout.addWidget(time_to)
        time_layout.addWidget(self._end_edit)
        time_layout.addStretch()
        
        form_layout.addRow(time_label, time_widget)
        
        hint_label = QLabel(f"提示：签到超时时间为预约开始后 {CHECKIN_TIMEOUT_MINUTES} 分钟")
        hint_label.setStyleSheet(f"""
            font-size: 12px;
            color: {COLORS["text_tertiary"]};
            padding-left: 4px;
        """)
        form_layout.addRow(None, hint_label)
        
        notes_label = QLabel("备注：")
        self._notes_edit = QTextEdit()
        self._notes_edit.setPlaceholderText("选填，可填写预约原因等信息")
        self._notes_edit.setMaximumHeight(80)
        form_layout.addRow(notes_label, self._notes_edit)
        
        layout.addLayout(form_layout)
        
        self._error_label = QLabel("")
        self._error_label.setStyleSheet(f"""
            color: {COLORS["danger"]};
            font-size: 13px;
            padding: 8px 12px;
            background-color: {COLORS["timeout_bg"]};
            border-radius: 6px;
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
        self._error_label.setText(message)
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
