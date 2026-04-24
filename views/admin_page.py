from datetime import datetime, date, time
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QComboBox, QLineEdit, QSpinBox,
    QMessageBox, QAbstractItemView,
    QStackedWidget, QSizePolicy
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QColor

from config.settings import COLORS, STATES, CARD, TYPOGRAPHY
from database.db_manager import db_manager
from services.seat_service import seat_service
from widgets.stat_card import StatCard
from utils.toast import Toast
from utils.dialogs import show_confirm, show_message, BaseDialog
from utils.helpers import DateTimeHelper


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


class TabButton(QPushButton):
    def __init__(self, text: str, icon: str = "", parent=None):
        super().__init__(parent)
        self._text = text
        self._icon = icon
        self._is_active = False
        self._init_ui()
    
    def _init_ui(self):
        self.setText(self._text)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(44)
        self.setMinimumWidth(120)
        self._update_style()
    
    def set_active(self, active: bool):
        self._is_active = active
        self._update_style()
    
    def _update_style(self):
        if self._is_active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: #2563EB;
                    color: #FFFFFF;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-size: 14px;
                    font-weight: 600;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: #F1F5F9;
                    color: #475569;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-size: 14px;
                    font-weight: 500;
                }}
                QPushButton:hover {{
                    background-color: #E2E8F0;
                    color: #0F172A;
                }}
            """)


class AddSeatDialog(BaseDialog):
    def __init__(self, parent=None, zone_list: List[str] = None):
        super().__init__(parent, "添加座位")
        self._zone_list = zone_list or ["A区", "B区", "C区", "D区"]
        self._init_form()
        self.set_positive_button("添加")
    
    def _init_form(self):
        layout = self.get_content_layout()
        
        form_layout = QVBoxLayout()
        form_layout.setSpacing(16)
        
        zone_row = QHBoxLayout()
        zone_label = QLabel("分区：")
        zone_label.setStyleSheet(f"""
            font-size: 14px;
            color: #475569;
            font-weight: 500;
        """)
        zone_row.addWidget(zone_label)
        
        self._zone_combo = QComboBox()
        self._zone_combo.addItems(self._zone_list)
        self._zone_combo.setEditable(True)
        self._zone_combo.setMinimumWidth(180)
        zone_row.addWidget(self._zone_combo)
        zone_row.addStretch()
        form_layout.addLayout(zone_row)
        
        seat_row = QHBoxLayout()
        seat_label = QLabel("座位编号：")
        seat_label.setStyleSheet(f"""
            font-size: 14px;
            color: #475569;
            font-weight: 500;
        """)
        seat_row.addWidget(seat_label)
        
        self._seat_edit = QLineEdit()
        self._seat_edit.setPlaceholderText("例如：A-01")
        self._seat_edit.setMinimumWidth(180)
        seat_row.addWidget(self._seat_edit)
        seat_row.addStretch()
        form_layout.addLayout(seat_row)
        
        pos_row = QHBoxLayout()
        
        row_label = QLabel("行号：")
        row_label.setStyleSheet(f"""
            font-size: 14px;
            color: #475569;
            font-weight: 500;
        """)
        pos_row.addWidget(row_label)
        
        self._row_spin = QSpinBox()
        self._row_spin.setMinimum(1)
        self._row_spin.setMaximum(99)
        self._row_spin.setValue(1)
        self._row_spin.setMinimumWidth(100)
        pos_row.addWidget(self._row_spin)
        
        pos_row.addSpacing(20)
        
        col_label = QLabel("列号：")
        col_label.setStyleSheet(f"""
            font-size: 14px;
            color: #475569;
            font-weight: 500;
        """)
        pos_row.addWidget(col_label)
        
        self._col_spin = QSpinBox()
        self._col_spin.setMinimum(1)
        self._col_spin.setMaximum(99)
        self._col_spin.setValue(1)
        self._col_spin.setMinimumWidth(100)
        pos_row.addWidget(self._col_spin)
        
        pos_row.addStretch()
        form_layout.addLayout(pos_row)
        
        batch_row = QHBoxLayout()
        batch_label = QLabel("批量添加：")
        batch_label.setStyleSheet(f"""
            font-size: 14px;
            color: #475569;
            font-weight: 500;
        """)
        batch_row.addWidget(batch_label)
        
        self._batch_check = QPushButton("批量添加")
        self._batch_check.setObjectName("SecondaryBtn")
        self._batch_check.setCursor(Qt.PointingHandCursor)
        self._batch_check.setCheckable(True)
        self._batch_check.clicked.connect(self._toggle_batch)
        self._batch_check.setMinimumWidth(100)
        batch_row.addWidget(self._batch_check)
        
        batch_row.addSpacing(12)
        
        count_label = QLabel("数量：")
        count_label.setStyleSheet(f"color: #475569; font-size: 14px;")
        batch_row.addWidget(count_label)
        
        self._batch_count = QSpinBox()
        self._batch_count.setMinimum(1)
        self._batch_count.setMaximum(20)
        self._batch_count.setValue(1)
        self._batch_count.setEnabled(False)
        self._batch_count.setMinimumWidth(80)
        batch_row.addWidget(self._batch_count)
        
        batch_row.addStretch()
        form_layout.addLayout(batch_row)
        
        layout.addLayout(form_layout)
        
        self._hint_label = QLabel("提示：座位编号、行号和列号用于在界面上定位座位")
        self._hint_label.setStyleSheet(f"""
            font-size: 12px;
            color: #94A3B8;
            padding-top: 8px;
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
        self._current_tab = 0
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
        stats_title = SectionTitle("今日统计概览")
        stats_header.addWidget(stats_title)
        stats_header.addStretch()
        stats_inner_layout.addLayout(stats_header)
        
        stats_separator = QFrame()
        stats_separator.setFrameShape(QFrame.HLine)
        stats_separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["border_color"]};
                border: none;
                max-height: 1px;
            }}
        """)
        stats_inner_layout.addWidget(stats_separator)
        
        stats_row_layout = QHBoxLayout()
        stats_row_layout.setSpacing(16)
        
        self._stat_today_total = StatCard("今日预约", "0", "📅", COLORS["primary"])
        self._stat_today_checkin = StatCard("今日签到", "0", "✅", COLORS["success"])
        self._stat_today_timeout = StatCard("今日超时", "0", "⏰", COLORS["warning"])
        self._stat_current_use = StatCard("当前使用中", "0", "👤", COLORS["info"])
        self._stat_total_seats = StatCard("总座位数", "0", "🪑", COLORS["text_secondary"])
        self._stat_locked = StatCard("已锁定", "0", "🔒", COLORS["danger"])
        
        stats_row_layout.addWidget(self._stat_today_total)
        stats_row_layout.addWidget(self._stat_today_checkin)
        stats_row_layout.addWidget(self._stat_today_timeout)
        stats_row_layout.addWidget(self._stat_current_use)
        stats_row_layout.addWidget(self._stat_total_seats)
        stats_row_layout.addWidget(self._stat_locked)
        stats_row_layout.addStretch()
        
        stats_inner_layout.addLayout(stats_row_layout)
        layout.addWidget(stats_card)
        
        tab_card = CardFrame()
        tab_inner_layout = QVBoxLayout(tab_card)
        tab_inner_layout.setContentsMargins(0, 0, 0, 0)
        tab_inner_layout.setSpacing(0)
        
        tab_header = QHBoxLayout()
        tab_header.setContentsMargins(20, 16, 20, 12)
        
        self._tab_seats = TabButton("座位管理", "🪑")
        self._tab_seats.set_active(True)
        self._tab_seats.clicked.connect(lambda: self._switch_tab(0))
        
        self._tab_tools = TabButton("管理工具", "⚙️")
        self._tab_tools.clicked.connect(lambda: self._switch_tab(1))
        
        tab_header.addWidget(self._tab_seats)
        tab_header.addWidget(self._tab_tools)
        tab_header.addStretch()
        
        tab_inner_layout.addLayout(tab_header)
        
        tab_separator = QFrame()
        tab_separator.setFrameShape(QFrame.HLine)
        tab_separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["border_color"]};
                border: none;
                max-height: 1px;
            }}
        """)
        tab_inner_layout.addWidget(tab_separator)
        
        self._tab_stack = QStackedWidget()
        self._tab_stack.setStyleSheet(f"""
            QStackedWidget {{
                background-color: {COLORS["bg_primary"]};
                border: none;
            }}
        """)
        
        self._seats_tab = self._create_seats_tab()
        self._tools_tab = self._create_tools_tab()
        
        self._tab_stack.addWidget(self._seats_tab)
        self._tab_stack.addWidget(self._tools_tab)
        
        tab_inner_layout.addWidget(self._tab_stack, 1)
        
        layout.addWidget(tab_card, 1)
    
    def _switch_tab(self, index: int):
        self._current_tab = index
        self._tab_seats.set_active(index == 0)
        self._tab_tools.set_active(index == 1)
        self._tab_stack.setCurrentIndex(index)
    
    def _create_seats_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 16, 20, 20)
        layout.setSpacing(16)
        
        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)
        
        self._add_seat_btn = QPushButton("+ 添加座位")
        self._add_seat_btn.setObjectName("PrimaryBtn")
        self._add_seat_btn.setCursor(Qt.PointingHandCursor)
        self._add_seat_btn.clicked.connect(self._add_seat)
        self._add_seat_btn.setMinimumWidth(110)
        self._add_seat_btn.setMinimumHeight(36)
        toolbar.addWidget(self._add_seat_btn)
        
        toolbar.addStretch()
        
        self._lock_btn = QPushButton("🔒 锁定选中")
        self._lock_btn.setObjectName("WarningBtn")
        self._lock_btn.setCursor(Qt.PointingHandCursor)
        self._lock_btn.clicked.connect(self._lock_selected)
        self._lock_btn.setMinimumWidth(100)
        self._lock_btn.setMinimumHeight(34)
        toolbar.addWidget(self._lock_btn)
        
        self._unlock_btn = QPushButton("🔓 解锁选中")
        self._unlock_btn.setObjectName("SuccessBtn")
        self._unlock_btn.setCursor(Qt.PointingHandCursor)
        self._unlock_btn.clicked.connect(self._unlock_selected)
        self._unlock_btn.setMinimumWidth(100)
        self._unlock_btn.setMinimumHeight(34)
        toolbar.addWidget(self._unlock_btn)
        
        self._delete_btn = QPushButton("🗑️ 删除选中")
        self._delete_btn.setObjectName("DangerBtn")
        self._delete_btn.setCursor(Qt.PointingHandCursor)
        self._delete_btn.clicked.connect(self._delete_selected)
        self._delete_btn.setMinimumWidth(100)
        self._delete_btn.setMinimumHeight(34)
        toolbar.addWidget(self._delete_btn)
        
        layout.addLayout(toolbar)
        
        self._seats_table = QTableWidget()
        self._seats_table.setColumnCount(6)
        self._seats_table.setHorizontalHeaderLabels([
            "ID", "座位编号", "分区", "位置", "状态", "操作"
        ])
        self._seats_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._seats_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self._seats_table.setAlternatingRowColors(False)
        self._seats_table.verticalHeader().setDefaultSectionSize(64)
        self._seats_table.horizontalHeader().setStretchLastSection(True)
        self._seats_table.setShowGrid(False)
        self._seats_table.verticalHeader().setVisible(False)
        
        self._seats_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._seats_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self._seats_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self._seats_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self._seats_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        
        self._seats_table.setColumnWidth(0, 60)
        self._seats_table.setColumnWidth(1, 110)
        self._seats_table.setColumnWidth(2, 80)
        self._seats_table.setColumnWidth(3, 100)
        self._seats_table.setColumnWidth(4, 150)
        
        self._seats_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                outline: none;
            }}
            QTableWidget::item {{
                padding: 14px 16px;
                border-bottom: 1px solid #F1F5F9;
                font-size: 14px;
                color: #0F172A;
            }}
            QTableWidget::item:selected {{
                background-color: #EFF6FF;
                color: #0F172A;
            }}
            QTableWidget::item:hover {{
                background-color: #F8FAFC;
            }}
        """)
        
        layout.addWidget(self._seats_table, 1)
        
        return widget
    
    def _create_tools_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 16, 20, 20)
        layout.setSpacing(20)
        
        tool_card = CardFrame()
        tool_inner_layout = QVBoxLayout(tool_card)
        tool_inner_layout.setContentsMargins(20, 20, 20, 20)
        tool_inner_layout.setSpacing(16)
        
        tool_header = QHBoxLayout()
        tool_title = SectionTitle("数据管理工具")
        tool_header.addWidget(tool_title)
        tool_header.addStretch()
        tool_inner_layout.addLayout(tool_header)
        
        hint_label = QLabel("这些工具可以帮助您管理系统数据，请谨慎操作。")
        hint_label.setStyleSheet(f"""
            font-size: 14px;
            color: #64748B;
            padding-bottom: 8px;
        """)
        tool_inner_layout.addWidget(hint_label)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(16)
        
        refresh_data_btn = QPushButton("🔄 刷新所有状态")
        refresh_data_btn.setObjectName("PrimaryBtn")
        refresh_data_btn.setCursor(Qt.PointingHandCursor)
        refresh_data_btn.clicked.connect(self._refresh_all_states)
        refresh_data_btn.setMinimumWidth(140)
        refresh_data_btn.setMinimumHeight(40)
        buttons_layout.addWidget(refresh_data_btn)
        
        gen_sample_btn = QPushButton("📊 生成示例数据")
        gen_sample_btn.setObjectName("SecondaryBtn")
        gen_sample_btn.setCursor(Qt.PointingHandCursor)
        gen_sample_btn.clicked.connect(self._generate_sample_data)
        gen_sample_btn.setMinimumWidth(140)
        gen_sample_btn.setMinimumHeight(40)
        buttons_layout.addWidget(gen_sample_btn)
        
        clear_data_btn = QPushButton("🗑️ 清空所有数据")
        clear_data_btn.setObjectName("DangerBtn")
        clear_data_btn.setCursor(Qt.PointingHandCursor)
        clear_data_btn.clicked.connect(self._clear_all_data)
        clear_data_btn.setMinimumWidth(140)
        clear_data_btn.setMinimumHeight(40)
        buttons_layout.addWidget(clear_data_btn)
        
        buttons_layout.addStretch()
        tool_inner_layout.addLayout(buttons_layout)
        
        layout.addWidget(tool_card)
        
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
            id_item.setForeground(QColor("#64748B"))
            self._seats_table.setItem(row_idx, 0, id_item)
            
            seat_num = QTableWidgetItem(seat.get('seat_number', ''))
            seat_num.setTextAlignment(Qt.AlignCenter)
            seat_num.setForeground(QColor("#0F172A"))
            seat_num.setFont(QFont("Microsoft YaHei", weight=QFont.Medium))
            self._seats_table.setItem(row_idx, 1, seat_num)
            
            zone = QTableWidgetItem(seat.get('zone', 'A区'))
            zone.setTextAlignment(Qt.AlignCenter)
            zone.setForeground(QColor("#475569"))
            self._seats_table.setItem(row_idx, 2, zone)
            
            pos = f"{seat.get('row_num', 1)}排{seat.get('col_num', 1)}座"
            pos_item = QTableWidgetItem(pos)
            pos_item.setTextAlignment(Qt.AlignCenter)
            pos_item.setForeground(QColor("#475569"))
            self._seats_table.setItem(row_idx, 3, pos_item)
            
            is_locked = seat.get('is_locked', 0)
            
            status_widget = QWidget()
            status_widget.setMinimumHeight(60)
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(4, 0, 4, 0)
            status_layout.setAlignment(Qt.AlignCenter)
            status_layout.setSpacing(0)
            
            if is_locked:
                status_label = QLabel("已锁定")
                status_label.setObjectName("StatusBadge")
                status_label.setAlignment(Qt.AlignCenter)
                status_label.setMinimumWidth(75)
                status_label.setMaximumWidth(75)
                status_label.setMinimumHeight(34)
                status_label.setMaximumHeight(34)
                status_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
                status_label.setStyleSheet(f"""
                    #StatusBadge {{
                        background-color: #FEE2E2;
                        color: #991B1B;
                        border: 2px solid #EF4444;
                        border-radius: 16px;
                        padding: 6px 12px;
                        font-size: 13px;
                        font-weight: 600;
                    }}
                """)
            else:
                status_label = QLabel("正常")
                status_label.setObjectName("StatusBadge")
                status_label.setAlignment(Qt.AlignCenter)
                status_label.setMinimumWidth(75)
                status_label.setMaximumWidth(75)
                status_label.setMinimumHeight(34)
                status_label.setMaximumHeight(34)
                status_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
                status_label.setStyleSheet(f"""
                    #StatusBadge {{
                        background-color: #D1FAE5;
                        color: #065F46;
                        border: 2px solid #10B981;
                        border-radius: 16px;
                        padding: 6px 12px;
                        font-size: 13px;
                        font-weight: 600;
                    }}
                """)
            
            status_layout.addWidget(status_label)
            self._seats_table.setCellWidget(row_idx, 4, status_widget)
            
            action_widget = QWidget()
            action_widget.setMinimumHeight(60)
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 0, 4, 0)
            action_layout.setSpacing(8)
            action_layout.setAlignment(Qt.AlignCenter)
            
            if is_locked:
                unlock_btn = QPushButton("解锁")
                unlock_btn.setObjectName("SuccessBtn")
                unlock_btn.setCursor(Qt.PointingHandCursor)
                unlock_btn.setMinimumWidth(70)
                unlock_btn.setMaximumWidth(70)
                unlock_btn.setMinimumHeight(34)
                unlock_btn.setMaximumHeight(34)
                unlock_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
                unlock_btn.clicked.connect(lambda checked, s=seat: self._toggle_lock(s, False))
                action_layout.addWidget(unlock_btn)
            else:
                lock_btn = QPushButton("锁定")
                lock_btn.setObjectName("WarningBtn")
                lock_btn.setCursor(Qt.PointingHandCursor)
                lock_btn.setMinimumWidth(70)
                lock_btn.setMaximumWidth(70)
                lock_btn.setMinimumHeight(34)
                lock_btn.setMaximumHeight(34)
                lock_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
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
