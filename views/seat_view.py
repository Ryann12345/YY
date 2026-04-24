from datetime import datetime, date, time, timedelta
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QGridLayout, QDateEdit,
    QPushButton, QComboBox, QGroupBox, QMessageBox,
    QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtGui import QFont, QColor, QPainter, QLinearGradient

from config.settings import COLORS, STATES, CHECKIN_TIMEOUT_MINUTES, CARD, TYPOGRAPHY, SPACING
from services.seat_service import seat_service, reservation_service
from widgets.seat_card import SeatCard, SeatStatusLegend
from widgets.stat_card import StatCard
from views.reservation_dialog import ReservationDialog
from utils.toast import Toast
from utils.helpers import StatusDisplay, DateTimeHelper


class CardFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CardContainer")
        self.setStyleSheet(f"""
            #CardContainer {{
                background-color: {COLORS["bg_primary"]};
                border-radius: {CARD["radius"]}px;
                border: 1px solid {COLORS["border_color"]};
            }}
        """)


class SectionTitle(QLabel):
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_xl"]}px;
            font-weight: 700;
            color: {COLORS["text_primary"]};
            padding: 0px;
        """)


class SeatView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_date = date.today()
        self._seat_cards: Dict[int, SeatCard] = {}
        self._init_ui()
        self.refresh()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(20)
        
        stats_card = CardFrame()
        stats_inner_layout = QVBoxLayout(stats_card)
        stats_inner_layout.setContentsMargins(20, 16, 20, 16)
        stats_inner_layout.setSpacing(16)
        
        stats_header = QHBoxLayout()
        stats_title = SectionTitle("实时状态概览")
        stats_header.addWidget(stats_title)
        stats_header.addStretch()
        stats_inner_layout.addLayout(stats_header)
        
        stats_row_layout = QHBoxLayout()
        stats_row_layout.setSpacing(16)
        
        self._stat_total = StatCard("总座位数", "0", "🪑", COLORS["primary"])
        self._stat_available = StatCard("空闲座位", "0", "✅", COLORS["success"])
        self._stat_reserved = StatCard("已预约", "0", "⏳", COLORS["warning"])
        self._stat_in_use = StatCard("使用中", "0", "👤", COLORS["info"])
        self._stat_locked = StatCard("已锁定", "0", "🔒", COLORS["text_secondary"])
        
        stats_row_layout.addWidget(self._stat_total)
        stats_row_layout.addWidget(self._stat_available)
        stats_row_layout.addWidget(self._stat_reserved)
        stats_row_layout.addWidget(self._stat_in_use)
        stats_row_layout.addWidget(self._stat_locked)
        stats_row_layout.addStretch()
        
        stats_inner_layout.addLayout(stats_row_layout)
        layout.addWidget(stats_card)
        
        controls_card = CardFrame()
        controls_inner_layout = QHBoxLayout(controls_card)
        controls_inner_layout.setContentsMargins(20, 16, 20, 16)
        controls_inner_layout.setSpacing(20)
        
        date_section = QHBoxLayout()
        date_section.setSpacing(12)
        
        date_label = QLabel("查看日期：")
        date_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_base"]}px;
            color: {COLORS["text_secondary"]};
            font-weight: 500;
        """)
        date_section.addWidget(date_label)
        
        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDate(QDate.currentDate())
        self._date_edit.setDisplayFormat("yyyy-MM-dd")
        self._date_edit.setMinimumDate(QDate.currentDate())
        self._date_edit.setMinimumWidth(120)
        self._date_edit.dateChanged.connect(self._on_date_changed)
        date_section.addWidget(self._date_edit)
        
        today_btn = QPushButton("今天")
        today_btn.setObjectName("SmallBtn")
        today_btn.setObjectName("SecondaryBtn")
        today_btn.setCursor(Qt.PointingHandCursor)
        today_btn.clicked.connect(self._go_to_today)
        today_btn.setMinimumWidth(70)
        date_section.addWidget(today_btn)
        
        controls_inner_layout.addLayout(date_section)
        controls_inner_layout.addStretch()
        
        legend = SeatStatusLegend()
        controls_inner_layout.addWidget(legend)
        
        layout.addWidget(controls_card)
        
        seat_area_card = CardFrame()
        seat_area_layout = QVBoxLayout(seat_area_card)
        seat_area_layout.setContentsMargins(0, 0, 0, 0)
        seat_area_layout.setSpacing(0)
        
        seat_area_header = QHBoxLayout()
        seat_area_header.setContentsMargins(20, 16, 20, 12)
        
        seat_area_title = SectionTitle("座位布局")
        seat_area_header.addWidget(seat_area_title)
        
        seat_area_header.addStretch()
        
        self._seat_count_label = QLabel("共 0 个座位")
        self._seat_count_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        seat_area_header.addWidget(self._seat_count_label)
        
        seat_area_layout.addLayout(seat_area_header)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["border_color"]};
                border: none;
                max-height: 1px;
            }}
        """)
        seat_area_layout.addWidget(separator)
        
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setObjectName("ContentContainer")
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self._scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self._scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background-color: {COLORS["bg_secondary"]};
                border: none;
                border-radius: 0px 0px {CARD["radius"]}px {CARD["radius"]}px;
            }}
        """)
        
        self._scroll_content = QWidget()
        self._scroll_layout = QVBoxLayout(self._scroll_content)
        self._scroll_layout.setContentsMargins(24, 24, 24, 24)
        self._scroll_layout.setSpacing(24)
        self._scroll_layout.addStretch()
        
        self._scroll_area.setWidget(self._scroll_content)
        seat_area_layout.addWidget(self._scroll_area, 1)
        
        layout.addWidget(seat_area_card, 1)
    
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
        
        self._seat_count_label.setText(f"共 {total} 个座位")
    
    def _render_seats(self, seats_by_zone: Dict[str, List[Dict]]):
        while self._scroll_layout.count() > 1:
            item = self._scroll_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self._seat_cards.clear()
        
        if not seats_by_zone:
            hint_card = CardFrame()
            hint_layout = QVBoxLayout(hint_card)
            hint_layout.setContentsMargins(40, 60, 40, 60)
            
            hint_icon = QLabel("🪑")
            hint_icon.setStyleSheet("font-size: 48px;")
            hint_icon.setAlignment(Qt.AlignCenter)
            hint_layout.addWidget(hint_icon)
            
            hint_label = QLabel("暂无座位数据，请在管理后台添加座位")
            hint_label.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_lg"]}px;
                color: {COLORS["text_secondary"]};
            """)
            hint_label.setAlignment(Qt.AlignCenter)
            hint_layout.addWidget(hint_label)
            
            self._scroll_layout.insertWidget(0, hint_card)
            return
        
        zones = sorted(seats_by_zone.keys())
        
        for zone in zones:
            zone_widget = self._create_zone_section(zone, seats_by_zone[zone])
            self._scroll_layout.insertWidget(self._scroll_layout.count() - 1, zone_widget)
    
    def _create_zone_section(self, zone_name: str, seats: List[Dict]) -> QFrame:
        zone_card = CardFrame()
        layout = QVBoxLayout(zone_card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        zone_header = QHBoxLayout()
        zone_header.setContentsMargins(20, 16, 20, 12)
        
        zone_title = QLabel(f" {zone_name} ")
        zone_title.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_lg"]}px;
            font-weight: 700;
            color: {COLORS["text_primary"]};
            padding: 4px 12px;
            background-color: {COLORS["primary_lighter"]};
            border-radius: 6px;
        """)
        zone_header.addWidget(zone_title)
        
        seat_count = len(seats)
        count_label = QLabel(f"{seat_count} 个座位")
        count_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        zone_header.addWidget(count_label)
        
        zone_header.addStretch()
        
        zone_available = sum(1 for s in seats if s['current_status'] == STATES["AVAILABLE"])
        available_label = QLabel(f"空闲 {zone_available} 个")
        available_label.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["success"]};
            font-weight: 500;
        """)
        zone_header.addWidget(available_label)
        
        layout.addLayout(zone_header)
        
        zone_separator = QFrame()
        zone_separator.setFrameShape(QFrame.HLine)
        zone_separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["border_color"]};
                border: none;
                max-height: 1px;
                margin-left: 20px;
                margin-right: 20px;
            }}
        """)
        layout.addWidget(zone_separator)
        
        if not seats:
            empty_hint = QLabel("该区域暂无座位")
            empty_hint.setAlignment(Qt.AlignCenter)
            empty_hint.setStyleSheet(f"""
                color: {COLORS["text_secondary"]};
                padding: 40px;
                font-size: {TYPOGRAPHY["font_size_base"]}px;
            """)
            layout.addWidget(empty_hint)
            return zone_card
        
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
        
        grid_container = QWidget()
        grid_layout = QGridLayout(grid_container)
        grid_layout.setContentsMargins(24, 20, 24, 20)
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
                    spacer.setFixedSize(120, 96)
                    grid_layout.addWidget(spacer, row_num - 1, col_num - min_col)
        
        layout.addWidget(grid_container)
        
        return zone_card
    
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
