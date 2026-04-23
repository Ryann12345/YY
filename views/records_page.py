from datetime import datetime, date, time
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QComboBox, QDateEdit, QLineEdit,
    QGroupBox, QMessageBox, QAbstractItemView
)
from PySide6.QtCore import Qt, QDate, QSize
from PySide6.QtGui import QFont, QColor

from config.settings import COLORS, RESERVATION_STATES
from database.db_manager import db_manager
from services.seat_service import reservation_service, seat_service
from config.theme import get_status_badge_style
from utils.helpers import StatusDisplay, DateTimeHelper
from utils.toast import Toast
from utils.dialogs import show_confirm, show_message


class RecordsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._filters = {}
        self._records: List[Dict] = []
        self._init_ui()
        self.refresh()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)
        
        filter_group = QGroupBox("筛选条件")
        filter_group.setStyleSheet(f"""
            QGroupBox {{
                border: 1px solid {COLORS["border_color"]};
                border-radius: 8px;
                margin-top: 16px;
                padding-top: 16px;
                font-weight: bold;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 16px;
                padding: 0 8px;
                background-color: {COLORS["bg_secondary"]};
            }}
        """)
        
        filter_layout = QHBoxLayout(filter_group)
        filter_layout.setContentsMargins(20, 16, 20, 16)
        filter_layout.setSpacing(16)
        
        date_from_label = QLabel("日期从：")
        self._date_from = QDateEdit()
        self._date_from.setCalendarPopup(True)
        self._date_from.setDate(QDate.currentDate().addDays(-30))
        self._date_from.setDisplayFormat("yyyy-MM-dd")
        filter_layout.addWidget(date_from_label)
        filter_layout.addWidget(self._date_from)
        
        date_to_label = QLabel("至：")
        self._date_to = QDateEdit()
        self._date_to.setCalendarPopup(True)
        self._date_to.setDate(QDate.currentDate())
        self._date_to.setDisplayFormat("yyyy-MM-dd")
        filter_layout.addWidget(date_to_label)
        filter_layout.addWidget(self._date_to)
        
        seat_label = QLabel("座位：")
        self._seat_filter = QLineEdit()
        self._seat_filter.setPlaceholderText("座位编号")
        self._seat_filter.setMaximumWidth(100)
        filter_layout.addWidget(seat_label)
        filter_layout.addWidget(self._seat_filter)
        
        user_label = QLabel("用户：")
        self._user_filter = QLineEdit()
        self._user_filter.setPlaceholderText("预约人姓名")
        self._user_filter.setMaximumWidth(100)
        filter_layout.addWidget(user_label)
        filter_layout.addWidget(self._user_filter)
        
        status_label = QLabel("状态：")
        self._status_filter = QComboBox()
        self._status_filter.addItem("全部状态", "")
        self._status_filter.addItem("已预约", RESERVATION_STATES["PENDING"])
        self._status_filter.addItem("已签到", RESERVATION_STATES["CHECKED_IN"])
        self._status_filter.addItem("已完成", RESERVATION_STATES["COMPLETED"])
        self._status_filter.addItem("已超时", RESERVATION_STATES["TIMEOUT"])
        self._status_filter.addItem("已取消", RESERVATION_STATES["CANCELLED"])
        filter_layout.addWidget(status_label)
        filter_layout.addWidget(self._status_filter)
        
        filter_layout.addStretch()
        
        self._search_btn = QPushButton("查询")
        self._search_btn.setObjectName("PrimaryBtn")
        self._search_btn.setCursor(Qt.PointingHandCursor)
        self._search_btn.clicked.connect(self.refresh)
        filter_layout.addWidget(self._search_btn)
        
        self._reset_btn = QPushButton("重置")
        self._reset_btn.setObjectName("SecondaryBtn")
        self._reset_btn.setCursor(Qt.PointingHandCursor)
        self._reset_btn.clicked.connect(self._reset_filters)
        filter_layout.addWidget(self._reset_btn)
        
        layout.addWidget(filter_group)
        
        table_toolbar = QHBoxLayout()
        table_toolbar.setSpacing(12)
        
        self._count_label = QLabel("共 0 条记录")
        self._count_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px;")
        table_toolbar.addWidget(self._count_label)
        
        table_toolbar.addStretch()
        
        self._cancel_btn = QPushButton("取消预约")
        self._cancel_btn.setObjectName("WarningBtn")
        self._cancel_btn.setCursor(Qt.PointingHandCursor)
        self._cancel_btn.clicked.connect(self._cancel_selected)
        table_toolbar.addWidget(self._cancel_btn)
        
        self._delete_btn = QPushButton("删除记录")
        self._delete_btn.setObjectName("DangerBtn")
        self._delete_btn.setCursor(Qt.PointingHandCursor)
        self._delete_btn.clicked.connect(self._delete_selected)
        table_toolbar.addWidget(self._delete_btn)
        
        layout.addLayout(table_toolbar)
        
        self._table = QTableWidget()
        self._table.setObjectName("ContentContainer")
        self._table.setColumnCount(9)
        self._table.setHorizontalHeaderLabels([
            "ID", "座位", "预约人", "联系方式", "日期", "时段", "状态", "签到时间", "操作"
        ])
        self._table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SingleSelection)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setDefaultSectionSize(44)
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        
        self._table.setColumnWidth(0, 50)
        self._table.setColumnWidth(1, 80)
        self._table.setColumnWidth(2, 90)
        self._table.setColumnWidth(3, 120)
        self._table.setColumnWidth(4, 100)
        self._table.setColumnWidth(5, 130)
        self._table.setColumnWidth(6, 90)
        self._table.setColumnWidth(7, 130)
        self._table.setColumnWidth(8, 80)
        
        self._table.itemClicked.connect(self._on_item_clicked)
        
        layout.addWidget(self._table, 1)
    
    def _get_filters(self) -> Dict:
        filters = {}
        
        date_from = self._date_from.date().toPython()
        date_to = self._date_to.date().toPython()
        if date_from <= date_to:
            filters['date_from'] = date_from.isoformat()
            filters['date_to'] = date_to.isoformat()
        
        seat_num = self._seat_filter.text().strip()
        if seat_num:
            filters['seat_number'] = seat_num
        
        user_name = self._user_filter.text().strip()
        if user_name:
            filters['user_name'] = user_name
        
        status = self._status_filter.currentData()
        if status:
            filters['status'] = status
        
        return filters
    
    def _reset_filters(self):
        self._date_from.setDate(QDate.currentDate().addDays(-30))
        self._date_to.setDate(QDate.currentDate())
        self._seat_filter.clear()
        self._user_filter.clear()
        self._status_filter.setCurrentIndex(0)
        self.refresh()
    
    def refresh(self):
        self._filters = self._get_filters()
        self._records = db_manager.get_all_reservations(self._filters)
        self._render_table()
    
    def _render_table(self):
        self._table.setRowCount(0)
        
        for row_idx, record in enumerate(self._records):
            self._table.insertRow(row_idx)
            
            id_item = QTableWidgetItem(str(record.get('id', '')))
            id_item.setData(Qt.UserRole, record.get('id'))
            id_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row_idx, 0, id_item)
            
            seat_item = QTableWidgetItem(record.get('seat_number', ''))
            seat_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row_idx, 1, seat_item)
            
            name_item = QTableWidgetItem(record.get('user_name', ''))
            self._table.setItem(row_idx, 2, name_item)
            
            contact = TextHelper.format_contact(record.get('user_contact', ''))
            contact_item = QTableWidgetItem(contact)
            self._table.setItem(row_idx, 3, contact_item)
            
            date_item = QTableWidgetItem(DateTimeHelper.format_date(record.get('reservation_date', '')))
            date_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row_idx, 4, date_item)
            
            start_t = DateTimeHelper.format_time(record.get('start_time', ''))
            end_t = DateTimeHelper.format_time(record.get('end_time', ''))
            time_str = f"{start_t} - {end_t}"
            time_item = QTableWidgetItem(time_str)
            time_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row_idx, 5, time_item)
            
            status = record.get('status', '')
            status_display = StatusDisplay.get_reservation_status_display(status)
            
            status_widget = QWidget()
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(8, 4, 8, 4)
            status_layout.setAlignment(Qt.AlignCenter)
            
            status_label = QLabel(status_display)
            status_label.setObjectName("StatusBadge")
            status_label.setAlignment(Qt.AlignCenter)
            status_label.setStyleSheet(get_status_badge_style(status))
            status_layout.addWidget(status_label)
            
            self._table.setCellWidget(row_idx, 6, status_widget)
            
            checkin_time = record.get('checkin_time')
            checkin_str = DateTimeHelper.format_datetime(checkin_time) if checkin_time else "未签到"
            checkin_item = QTableWidgetItem(checkin_str)
            checkin_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row_idx, 7, checkin_item)
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 4, 4, 4)
            action_layout.setAlignment(Qt.AlignCenter)
            
            detail_btn = QPushButton("详情")
            detail_btn.setObjectName("SmallBtn")
            detail_btn.setCursor(Qt.PointingHandCursor)
            detail_btn.setMaximumWidth(60)
            detail_btn.clicked.connect(lambda checked, r=record: self._show_detail(r))
            action_layout.addWidget(detail_btn)
            
            self._table.setCellWidget(row_idx, 8, action_widget)
        
        self._count_label.setText(f"共 {len(self._records)} 条记录")
    
    def _on_item_clicked(self, item: QTableWidgetItem):
        pass
    
    def _show_detail(self, record: Dict):
        res_id = record['id']
        seat_number = record.get('seat_number', '未知')
        user_name = record.get('user_name', '未知')
        contact = TextHelper.format_contact(record.get('user_contact', ''))
        res_date = DateTimeHelper.format_date_chinese(record.get('reservation_date', ''))
        start_t = DateTimeHelper.format_time(record.get('start_time', ''))
        end_t = DateTimeHelper.format_time(record.get('end_time', ''))
        status = StatusDisplay.get_reservation_status_display(record.get('status', ''))
        checkin_time = DateTimeHelper.format_datetime(record.get('checkin_time')) if record.get('checkin_time') else "未签到"
        notes = record.get('notes', '') or "无"
        
        message = (
            f"座位：{seat_number}\n"
            f"预约人：{user_name}\n"
            f"联系方式：{contact}\n"
            f"日期：{res_date}\n"
            f"时段：{start_t} - {end_t}\n"
            f"状态：{status}\n"
            f"签到时间：{checkin_time}\n"
            f"备注：{notes}"
        )
        
        show_message(self, "预约详情", message)
    
    def _get_selected_record(self) -> Optional[Dict]:
        selected = self._table.selectedItems()
        if not selected:
            return None
        
        row = selected[0].row()
        if 0 <= row < len(self._records):
            return self._records[row]
        return None
    
    def _cancel_selected(self):
        record = self._get_selected_record()
        if not record:
            Toast.warning(self, "请先选择一条记录")
            return
        
        status = record.get('status', '')
        if status not in [RESERVATION_STATES["PENDING"], RESERVATION_STATES["CHECKED_IN"]]:
            Toast.warning(self, "只有已预约或已签到的记录可以取消")
            return
        
        seat_number = record.get('seat_number', '未知')
        user_name = record.get('user_name', '未知')
        
        if show_confirm(self, "取消预约", 
                       f"确定要取消座位 {seat_number} 的预约吗？\n预约人：{user_name}",
                       confirm_text="确认取消", danger=True):
            success, msg = reservation_service.cancel_reservation(record['id'])
            if success:
                Toast.success(self, "已取消预约")
                self.refresh()
            else:
                Toast.error(self, msg)
    
    def _delete_selected(self):
        record = self._get_selected_record()
        if not record:
            Toast.warning(self, "请先选择一条记录")
            return
        
        seat_number = record.get('seat_number', '未知')
        user_name = record.get('user_name', '未知')
        res_date = DateTimeHelper.format_date(record.get('reservation_date', ''))
        
        if show_confirm(self, "删除记录", 
                       f"确定要删除这条预约记录吗？\n\n座位：{seat_number}\n预约人：{user_name}\n日期：{res_date}\n\n此操作不可恢复！",
                       confirm_text="确认删除", danger=True):
            try:
                db_manager.delete_reservation(record['id'])
                Toast.success(self, "记录已删除")
                self.refresh()
            except Exception as e:
                Toast.error(self, f"删除失败：{str(e)}")


from utils.helpers import TextHelper
