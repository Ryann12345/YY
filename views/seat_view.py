from datetime import datetime, date, time, timedelta
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QGridLayout, QDateEdit,
    QPushButton, QComboBox, QGroupBox, QMessageBox
)
from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtGui import QFont

from config.settings import COLORS, STATES, CHECKIN_TIMEOUT_MINUTES
from services.seat_service import seat_service, reservation_service
from widgets.seat_card import SeatCard, SeatStatusLegend
from widgets.stat_card import StatCard
from views.reservation_dialog import ReservationDialog
from utils.toast import Toast
from utils.helpers import StatusDisplay, DateTimeHelper


class SeatView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_date = date.today()
        self._seat_cards: Dict[int, SeatCard] = {}
        self._init_ui()
        self.refresh()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)
        
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        self._stat_total = StatCard("总座位数", "0", "🪑", COLORS["primary"])
        self._stat_available = StatCard("空闲座位", "0", "✅", COLORS["success"])
        self._stat_reserved = StatCard("已预约", "0", "⏳", COLORS["warning"])
        self._stat_in_use = StatCard("使用中", "0", "👤", COLORS["info"])
        self._stat_locked = StatCard("已锁定", "0", "🔒", COLORS["text_secondary"])
        
        stats_layout.addWidget(self._stat_total)
        stats_layout.addWidget(self._stat_available)
        stats_layout.addWidget(self._stat_reserved)
        stats_layout.addWidget(self._stat_in_use)
        stats_layout.addWidget(self._stat_locked)
        stats_layout.addStretch()
        
        layout.addLayout(stats_layout)
        
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(16)
        
        date_label = QLabel("查看日期：")
        date_label.setStyleSheet(f"font-size: 14px; color: {COLORS['text_secondary']};")
        controls_layout.addWidget(date_label)
        
        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDate(QDate.currentDate())
        self._date_edit.setDisplayFormat("yyyy-MM-dd")
        self._date_edit.setMinimumDate(QDate.currentDate())
        self._date_edit.dateChanged.connect(self._on_date_changed)
        controls_layout.addWidget(self._date_edit)
        
        today_btn = QPushButton("今天")
        today_btn.setObjectName("SmallBtn")
        today_btn.setCursor(Qt.PointingHandCursor)
        today_btn.clicked.connect(self._go_to_today)
        controls_layout.addWidget(today_btn)
        
        controls_layout.addStretch()
        
        legend = SeatStatusLegend()
        controls_layout.addWidget(legend)
        
        layout.addLayout(controls_layout)
        
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setObjectName("ContentContainer")
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self._scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        self._scroll_content = QWidget()
        self._scroll_layout = QVBoxLayout(self._scroll_content)
        self._scroll_layout.setContentsMargins(20, 20, 20, 20)
        self._scroll_layout.setSpacing(24)
        self._scroll_layout.addStretch()
        
        self._scroll_area.setWidget(self._scroll_content)
        layout.addWidget(self._scroll_area, 1)
    
    def refresh(self):
        check_time = datetime.combine(self._current_date, time(12, 0))
        if self._current_date == date.today():
            check_time = datetime.now()
        
        seats_by_zone = seat_service.get_seats_by_zone(check_time)
        
        self._update_stats(seats_by_zone)
        self._render_seats(seats_by_zone)
    
    def _update_stats(self, seats_by_zone: Dict[str, List[Dict]]):
        all_seats = []
        for zone_seats in seats_by_zone.values():
            all_seats.extend(zone_seats)
        
        total = len(all_seats)
        available = sum(1 for s in all_seats if s['current_status'] == STATES["AVAILABLE"])
        reserved = sum(1 for s in all_seats if s['current_status'] == STATES["RESERVED"])
        in_use = sum(1 for s in all_seats if s['current_status'] == STATES["IN_USE"])
        locked = sum(1 for s in all_seats if s['current_status'] == STATES["LOCKED"])
        
        self._stat_total.set_value(str(total))
        self._stat_available.set_value(str(available))
        self._stat_reserved.set_value(str(reserved))
        self._stat_in_use.set_value(str(in_use))
        self._stat_locked.set_value(str(locked))
    
    def _render_seats(self, seats_by_zone: Dict[str, List[Dict]]):
        while self._scroll_layout.count() > 1:
            item = self._scroll_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self._seat_cards.clear()
        
        if not seats_by_zone:
            hint_label = QLabel("暂无座位数据，请在管理后台添加座位")
            hint_label.setStyleSheet(f"""
                font-size: 16px;
                color: {COLORS["text_secondary"]};
                padding: 40px;
            """)
            hint_label.setAlignment(Qt.AlignCenter)
            self._scroll_layout.insertWidget(0, hint_label)
            return
        
        zones = sorted(seats_by_zone.keys())
        
        for zone in zones:
            zone_widget = self._create_zone_section(zone, seats_by_zone[zone])
            self._scroll_layout.insertWidget(self._scroll_layout.count() - 1, zone_widget)
    
    def _create_zone_section(self, zone_name: str, seats: List[Dict]) -> QGroupBox:
        group = QGroupBox(f" {zone_name} ")
        group.setStyleSheet(f"""
            QGroupBox {{
                border: 1px solid {COLORS["border_color"]};
                border-radius: 8px;
                margin-top: 16px;
                padding-top: 16px;
                font-weight: bold;
                font-size: 15px;
                color: {COLORS["text_primary"]};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 16px;
                padding: 0 8px;
                background-color: {COLORS["bg_secondary"]};
            }}
        """)
        
        if not seats:
            layout = QVBoxLayout(group)
            hint = QLabel("该区域暂无座位")
            hint.setAlignment(Qt.AlignCenter)
            hint.setStyleSheet(f"color: {COLORS['text_secondary']}; padding: 20px;")
            layout.addWidget(hint)
            return group
        
        rows = {}
        for seat in seats:
            row = seat['row_num']
            if row not in rows:
                rows[row] = {}
            rows[row][seat['col_num']] = seat
        
        max_row = max(rows.keys()) if rows else 0
        all_cols = set()
        for row_seats in rows.values():
            all_cols.update(row_seats.keys())
        min_col = min(all_cols) if all_cols else 1
        max_col = max(all_cols) if all_cols else 1
        
        grid_layout = QGridLayout()
        grid_layout.setContentsMargins(20, 20, 20, 20)
        grid_layout.setSpacing(16)
        
        for row_num in range(1, max_row + 1):
            for col_num in range(min_col, max_col + 1):
                seat = rows.get(row_num, {}).get(col_num)
                if seat:
                    card = SeatCard(seat)
                    card.clicked.connect(self._on_seat_clicked)
                    self._seat_cards[seat['id']] = card
                    grid_layout.addWidget(card, row_num - 1, col_num - min_col)
                else:
                    spacer = QLabel()
                    spacer.setFixedSize(110, 90)
                    grid_layout.addWidget(spacer, row_num - 1, col_num - min_col)
        
        group.setLayout(grid_layout)
        return group
    
    def _on_seat_clicked(self, seat_data: dict):
        seat_id = seat_data['id']
        status = seat_data.get('current_status', STATES["AVAILABLE"])
        reservation = seat_data.get('current_reservation')
        
        if status == STATES["LOCKED"]:
            Toast.warning(self, "该座位已被锁定，无法预约")
            return
        
        if self._current_date != date.today():
            if status == STATES["AVAILABLE"]:
                self._show_reservation_dialog(seat_id)
            else:
                Toast.info(self, "该座位在所选日期已被预约")
            return
        
        if status == STATES["AVAILABLE"]:
            self._show_reservation_dialog(seat_id)
        
        elif status == STATES["RESERVED"] and reservation:
            self._show_reservation_details(reservation)
        
        elif status == STATES["IN_USE"] and reservation:
            self._show_reservation_details(reservation)
        
        elif status == STATES["TIMEOUT"] and reservation:
            Toast.info(self, "该预约已超时，座位已释放")
    
    def _show_reservation_dialog(self, seat_id: int):
        dialog = ReservationDialog(self, seat_id, self._current_date)
        if dialog.exec() == ReservationDialog.Accepted:
            Toast.success(self, "预约成功")
            self.refresh()
    
    def _show_reservation_details(self, reservation: dict):
        from utils.dialogs import show_confirm, show_message
        
        res_id = reservation['id']
        status = reservation.get('status', '')
        seat_number = reservation.get('seat_number', '未知')
        user_name = reservation.get('user_name', '未知')
        start_time = DateTimeHelper.format_time(reservation.get('start_time'))
        end_time = DateTimeHelper.format_time(reservation.get('end_time'))
        
        checkin_available, _ = seat_service.checkin_available(res_id)
        
        message = f"座位：{seat_number}\n预约人：{user_name}\n时间：{start_time} - {end_time}\n状态：{StatusDisplay.get_reservation_status_display(status)}"
        
        buttons = []
        if checkin_available:
            if show_confirm(self, "预约详情", message + "\n\n是否现在签到？", 
                           confirm_text="签到", cancel_text="取消"):
                success, msg = seat_service.perform_checkin(res_id)
                if success:
                    Toast.success(self, "签到成功")
                    self.refresh()
                else:
                    Toast.error(self, msg)
        else:
            show_message(self, "预约详情", message)
    
    def _on_date_changed(self, new_date: QDate):
        self._current_date = new_date.toPython()
        self.refresh()
    
    def _go_to_today(self):
        self._current_date = date.today()
        self._date_edit.setDate(QDate.currentDate())
        self.refresh()
