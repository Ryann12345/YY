from datetime import datetime, date, time
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QComboBox, QLineEdit, QSpinBox,
    QGroupBox, QFormLayout, QMessageBox, QAbstractItemView,
    QTabWidget, QStackedWidget
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor

from config.settings import COLORS, STATES
from database.db_manager import db_manager
from services.seat_service import seat_service
from widgets.stat_card import StatCard
from widgets.seat_card import SeatStatusLegend
from utils.toast import Toast
from utils.dialogs import show_confirm, show_message, BaseDialog
from utils.helpers import DateTimeHelper


class AddSeatDialog(BaseDialog):
    def __init__(self, parent=None, zone_list: List[str] = None):
        super().__init__(parent, "添加座位")
        self._zone_list = zone_list or ["A区", "B区", "C区", "D区"]
        self._init_form()
        self.set_positive_button("添加")
    
    def _init_form(self):
        layout = self.get_content_layout()
        
        form_layout = QFormLayout()
        form_layout.setSpacing(16)
        form_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        zone_label = QLabel("分区：")
        self._zone_combo = QComboBox()
        self._zone_combo.addItems(self._zone_list)
        self._zone_combo.setEditable(True)
        form_layout.addRow(zone_label, self._zone_combo)
        
        seat_label = QLabel("座位编号：")
        self._seat_edit = QLineEdit()
        self._seat_edit.setPlaceholderText("例如：A-01")
        form_layout.addRow(seat_label, self._seat_edit)
        
        row_label = QLabel("行号：")
        self._row_spin = QSpinBox()
        self._row_spin.setMinimum(1)
        self._row_spin.setMaximum(99)
        self._row_spin.setValue(1)
        form_layout.addRow(row_label, self._row_spin)
        
        col_label = QLabel("列号：")
        self._col_spin = QSpinBox()
        self._col_spin.setMinimum(1)
        self._col_spin.setMaximum(99)
        self._col_spin.setValue(1)
        form_layout.addRow(col_label, self._col_spin)
        
        batch_label = QLabel("批量添加：")
        batch_widget = QWidget()
        batch_layout = QHBoxLayout(batch_widget)
        batch_layout.setContentsMargins(0, 0, 0, 0)
        batch_layout.setSpacing(8)
        
        self._batch_check = QPushButton("批量添加")
        self._batch_check.setObjectName("SecondaryBtn")
        self._batch_check.setCursor(Qt.PointingHandCursor)
        self._batch_check.setCheckable(True)
        self._batch_check.clicked.connect(self._toggle_batch)
        
        batch_layout.addWidget(self._batch_check)
        batch_layout.addWidget(QLabel("数量："))
        self._batch_count = QSpinBox()
        self._batch_count.setMinimum(1)
        self._batch_count.setMaximum(20)
        self._batch_count.setValue(1)
        self._batch_count.setEnabled(False)
        batch_layout.addWidget(self._batch_count)
        batch_layout.addStretch()
        
        form_layout.addRow(batch_label, batch_widget)
        
        layout.addLayout(form_layout)
        
        self._hint_label = QLabel("提示：座位编号、行号和列号用于在界面上定位座位")
        self._hint_label.setStyleSheet(f"""
            font-size: 12px;
            color: {COLORS["text_tertiary"]};
            padding: 4px;
        """)
        layout.addWidget(self._hint_label)
        
        self._is_batch = False
    
    def _toggle_batch(self, checked):
        self._is_batch = checked
        self._batch_count.setEnabled(checked)
        if checked:
            self.set_positive_button(f"批量添加 {self._batch_count.value()} 个")
        else:
            self.set_positive_button("添加")
    
    def get_seat_data(self) -> Dict:
        return {
            "zone": self._zone_combo.currentText().strip() or "A区",
            "seat_number": self._seat_edit.text().strip(),
            "row_num": self._row_spin.value(),
            "col_num": self._col_spin.value(),
            "is_batch": self._is_batch,
            "batch_count": self._batch_count.value() if self._is_batch else 1,
        }
    
    def accept(self):
        data = self.get_seat_data()
        
        if not data['seat_number']:
            Toast.error(self, "请输入座位编号")
            return
        
        existing = db_manager.get_seat_by_number(data['seat_number'])
        if existing and not data['is_batch']:
            Toast.error(self, f"座位编号 {data['seat_number']} 已存在")
            return
        
        super().accept()


class AdminPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._seats: List[Dict] = []
        self._init_ui()
        self.refresh()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)
        
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        self._stat_today_total = StatCard("今日预约", "0", "📅", COLORS["primary"])
        self._stat_today_checkin = StatCard("今日签到", "0", "✅", COLORS["success"])
        self._stat_today_timeout = StatCard("今日超时", "0", "⏰", COLORS["warning"])
        self._stat_current_use = StatCard("当前使用中", "0", "👤", COLORS["info"])
        self._stat_total_seats = StatCard("总座位数", "0", "🪑", COLORS["text_secondary"])
        self._stat_locked = StatCard("已锁定", "0", "🔒", COLORS["danger"])
        
        stats_layout.addWidget(self._stat_today_total)
        stats_layout.addWidget(self._stat_today_checkin)
        stats_layout.addWidget(self._stat_today_timeout)
        stats_layout.addWidget(self._stat_current_use)
        stats_layout.addWidget(self._stat_total_seats)
        stats_layout.addWidget(self._stat_locked)
        stats_layout.addStretch()
        
        layout.addLayout(stats_layout)
        
        self._tabs = QTabWidget()
        self._tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {COLORS["border_color"]};
                border-radius: 8px;
                background-color: {COLORS["bg_primary"]};
            }}
            QTabBar::tab {{
                background-color: {COLORS["bg_tertiary"]};
                color: {COLORS["text_secondary"]};
                padding: 12px 24px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 4px;
                font-size: 14px;
            }}
            QTabBar::tab:selected {{
                background-color: {COLORS["bg_primary"]};
                color: {COLORS["primary"]};
                font-weight: bold;
            }}
            QTabBar::tab:hover:!selected {{
                background-color: {COLORS["border_color"]};
            }}
        """)
        
        self._seats_tab = self._create_seats_tab()
        self._tools_tab = self._create_tools_tab()
        
        self._tabs.addTab(self._seats_tab, "  座位管理  ")
        self._tabs.addTab(self._tools_tab, "  管理工具  ")
        
        layout.addWidget(self._tabs, 1)
    
    def _create_seats_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)
        
        self._add_seat_btn = QPushButton("+ 添加座位")
        self._add_seat_btn.setObjectName("PrimaryBtn")
        self._add_seat_btn.setCursor(Qt.PointingHandCursor)
        self._add_seat_btn.clicked.connect(self._add_seat)
        toolbar.addWidget(self._add_seat_btn)
        
        toolbar.addStretch()
        
        self._lock_btn = QPushButton("锁定选中")
        self._lock_btn.setObjectName("WarningBtn")
        self._lock_btn.setCursor(Qt.PointingHandCursor)
        self._lock_btn.clicked.connect(self._lock_selected)
        toolbar.addWidget(self._lock_btn)
        
        self._unlock_btn = QPushButton("解锁选中")
        self._unlock_btn.setObjectName("SuccessBtn")
        self._unlock_btn.setCursor(Qt.PointingHandCursor)
        self._unlock_btn.clicked.connect(self._unlock_selected)
        toolbar.addWidget(self._unlock_btn)
        
        self._delete_btn = QPushButton("删除选中")
        self._delete_btn.setObjectName("DangerBtn")
        self._delete_btn.setCursor(Qt.PointingHandCursor)
        self._delete_btn.clicked.connect(self._delete_selected)
        toolbar.addWidget(self._delete_btn)
        
        layout.addLayout(toolbar)
        
        self._seats_table = QTableWidget()
        self._seats_table.setColumnCount(6)
        self._seats_table.setHorizontalHeaderLabels([
            "ID", "座位编号", "分区", "位置", "状态", "操作"
        ])
        self._seats_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._seats_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self._seats_table.setAlternatingRowColors(True)
        self._seats_table.verticalHeader().setDefaultSectionSize(44)
        self._seats_table.horizontalHeader().setStretchLastSection(True)
        
        self._seats_table.setColumnWidth(0, 50)
        self._seats_table.setColumnWidth(1, 100)
        self._seats_table.setColumnWidth(2, 80)
        self._seats_table.setColumnWidth(3, 100)
        self._seats_table.setColumnWidth(4, 100)
        
        layout.addWidget(self._seats_table, 1)
        
        return widget
    
    def _create_tools_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(20)
        
        tool_group = QGroupBox("数据管理")
        tool_layout = QVBoxLayout(tool_group)
        tool_layout.setContentsMargins(20, 20, 20, 20)
        tool_layout.setSpacing(16)
        
        hint_label = QLabel("这些工具可以帮助您管理系统数据，请谨慎操作。")
        hint_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px;")
        tool_layout.addWidget(hint_label)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(16)
        
        refresh_data_btn = QPushButton("刷新所有状态")
        refresh_data_btn.setObjectName("PrimaryBtn")
        refresh_data_btn.setCursor(Qt.PointingHandCursor)
        refresh_data_btn.clicked.connect(self._refresh_all_states)
        buttons_layout.addWidget(refresh_data_btn)
        
        gen_sample_btn = QPushButton("生成示例数据")
        gen_sample_btn.setObjectName("SecondaryBtn")
        gen_sample_btn.setCursor(Qt.PointingHandCursor)
        gen_sample_btn.clicked.connect(self._generate_sample_data)
        buttons_layout.addWidget(gen_sample_btn)
        
        clear_data_btn = QPushButton("清空所有数据")
        clear_data_btn.setObjectName("DangerBtn")
        clear_data_btn.setCursor(Qt.PointingHandCursor)
        clear_data_btn.clicked.connect(self._clear_all_data)
        buttons_layout.addWidget(clear_data_btn)
        
        buttons_layout.addStretch()
        tool_layout.addLayout(buttons_layout)
        
        layout.addWidget(tool_group)
        layout.addStretch()
        
        return widget
    
    def refresh(self):
        stats = db_manager.get_today_statistics()
        
        self._stat_today_total.set_value(str(stats['today_total']))
        self._stat_today_checkin.set_value(str(stats['today_checked_in']))
        self._stat_today_timeout.set_value(str(stats['today_timeout']))
        self._stat_current_use.set_value(str(stats['current_in_use']))
        self._stat_total_seats.set_value(str(stats['total_seats']))
        self._stat_locked.set_value(str(stats['locked_seats']))
        
        self._refresh_seats_table()
    
    def _refresh_seats_table(self):
        self._seats = db_manager.get_all_seats()
        self._seats_table.setRowCount(0)
        
        for row_idx, seat in enumerate(self._seats):
            self._seats_table.insertRow(row_idx)
            
            id_item = QTableWidgetItem(str(seat.get('id', '')))
            id_item.setData(Qt.UserRole, seat.get('id'))
            id_item.setTextAlignment(Qt.AlignCenter)
            self._seats_table.setItem(row_idx, 0, id_item)
            
            seat_num = QTableWidgetItem(seat.get('seat_number', ''))
            seat_num.setTextAlignment(Qt.AlignCenter)
            self._seats_table.setItem(row_idx, 1, seat_num)
            
            zone = QTableWidgetItem(seat.get('zone', 'A区'))
            zone.setTextAlignment(Qt.AlignCenter)
            self._seats_table.setItem(row_idx, 2, zone)
            
            pos = f"{seat.get('row_num', 1)}排{seat.get('col_num', 1)}座"
            pos_item = QTableWidgetItem(pos)
            pos_item.setTextAlignment(Qt.AlignCenter)
            self._seats_table.setItem(row_idx, 3, pos_item)
            
            is_locked = seat.get('is_locked', 0)
            status_text = "已锁定" if is_locked else "正常"
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            if is_locked:
                status_item.setForeground(QColor(COLORS["danger"]))
            self._seats_table.setItem(row_idx, 4, status_item)
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 4, 4, 4)
            action_layout.setSpacing(8)
            action_layout.setAlignment(Qt.AlignCenter)
            
            if is_locked:
                unlock_btn = QPushButton("解锁")
                unlock_btn.setObjectName("SmallBtn")
                unlock_btn.setStyleSheet(f"""
                    #SmallBtn {{
                        background-color: {COLORS["success"]};
                        color: white;
                    }}
                    #SmallBtn:hover {{
                        background-color: {COLORS["success_hover"]};
                    }}
                """)
                unlock_btn.setCursor(Qt.PointingHandCursor)
                unlock_btn.clicked.connect(lambda checked, s=seat: self._toggle_lock(s, False))
                action_layout.addWidget(unlock_btn)
            else:
                lock_btn = QPushButton("锁定")
                lock_btn.setObjectName("SmallBtn")
                lock_btn.setStyleSheet(f"""
                    #SmallBtn {{
                        background-color: {COLORS["warning"]};
                        color: white;
                    }}
                    #SmallBtn:hover {{
                        background-color: {COLORS["warning_hover"]};
                    }}
                """)
                lock_btn.setCursor(Qt.PointingHandCursor)
                lock_btn.clicked.connect(lambda checked, s=seat: self._toggle_lock(s, True))
                action_layout.addWidget(lock_btn)
            
            self._seats_table.setCellWidget(row_idx, 5, action_widget)
    
    def _get_selected_seat(self) -> Optional[Dict]:
        selected = self._seats_table.selectedItems()
        if not selected:
            return None
        
        row = selected[0].row()
        if 0 <= row < len(self._seats):
            return self._seats[row]
        return None
    
    def _add_seat(self):
        zones = list(set(s.get('zone', 'A区') for s in self._seats))
        zones = sorted(zones) if zones else ["A区", "B区", "C区", "D区"]
        
        dialog = AddSeatDialog(self, zones)
        if dialog.exec() == AddSeatDialog.Accepted:
            data = dialog.get_seat_data()
            
            if data['is_batch']:
                count = data['batch_count']
                base_num = data['row_num']
                for i in range(count):
                    seat_num = f"{data['zone'][-1]}{base_num + i:02d}"
                    try:
                        db_manager.create_seat(seat_num, data['zone'], data['row_num'], data['col_num'] + i)
                    except Exception as e:
                        Toast.warning(self, f"座位 {seat_num} 创建失败：{str(e)}")
                Toast.success(self, f"已添加 {count} 个座位")
            else:
                try:
                    db_manager.create_seat(
                        data['seat_number'], data['zone'],
                        data['row_num'], data['col_num']
                    )
                    Toast.success(self, "座位添加成功")
                except Exception as e:
                    Toast.error(self, f"添加失败：{str(e)}")
            
            self.refresh()
    
    def _toggle_lock(self, seat: Dict, lock: bool):
        seat_id = seat['id']
        seat_num = seat.get('seat_number', '未知')
        
        action = "锁定" if lock else "解锁"
        if show_confirm(self, f"{action}座位", 
                       f"确定要{action}座位 {seat_num} 吗？"):
            success = db_manager.lock_seat(seat_id, lock)
            if success:
                Toast.success(self, f"座位已{action}")
                self.refresh()
            else:
                Toast.error(self, "操作失败")
    
    def _lock_selected(self):
        seat = self._get_selected_seat()
        if not seat:
            Toast.warning(self, "请先选择一个座位")
            return
        if seat.get('is_locked', 0):
            Toast.info(self, "该座位已经是锁定状态")
            return
        self._toggle_lock(seat, True)
    
    def _unlock_selected(self):
        seat = self._get_selected_seat()
        if not seat:
            Toast.warning(self, "请先选择一个座位")
            return
        if not seat.get('is_locked', 0):
            Toast.info(self, "该座位已经是解锁状态")
            return
        self._toggle_lock(seat, False)
    
    def _delete_selected(self):
        seat = self._get_selected_seat()
        if not seat:
            Toast.warning(self, "请先选择一个座位")
            return
        
        seat_num = seat.get('seat_number', '未知')
        seat_id = seat['id']
        
        reservations = db_manager.get_reservations_by_seat(seat_id)
        has_records = len(reservations) > 0
        
        msg = f"确定要删除座位 {seat_num} 吗？"
        if has_records:
            msg += f"\n\n该座位存在 {len(reservations)} 条预约记录，无法删除！\n请先删除所有预约记录。"
        
        if has_records:
            show_message(self, "无法删除", msg, msg_type="warning")
            return
        
        if show_confirm(self, "删除座位", msg, confirm_text="确认删除", danger=True):
            try:
                db_manager.delete_seat(seat_id)
                Toast.success(self, "座位已删除")
                self.refresh()
            except ValueError as e:
                Toast.error(self, str(e))
            except Exception as e:
                Toast.error(self, f"删除失败：{str(e)}")
    
    def _refresh_all_states(self):
        timeout_count = seat_service.process_timeouts()
        completed_count = seat_service.process_completed()
        Toast.success(self, f"已处理：{timeout_count} 个超时，{completed_count} 个已完成")
        self.refresh()
    
    def _generate_sample_data(self):
        from services.sample_data import SampleDataGenerator
        SampleDataGenerator.generate_all()
        Toast.success(self, "示例数据已生成")
        self.refresh()
    
    def _clear_all_data(self):
        if show_confirm(self, "清空数据", 
                       "确定要清空所有数据吗？\n\n这将删除所有座位和预约记录！\n此操作不可恢复！",
                       confirm_text="确认清空", danger=True):
            try:
                from services.sample_data import SampleDataGenerator
                SampleDataGenerator.clear_all()
                Toast.success(self, "数据已清空")
                self.refresh()
            except Exception as e:
                Toast.error(self, f"操作失败：{str(e)}")
