from datetime import datetime, date, time, timedelta
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QComboBox, QDateEdit, QGroupBox,
    QAbstractItemView, QGridLayout, QScrollArea,
    QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, QDate, QMargins
from PySide6.QtGui import QFont, QColor, QPainter, QPen, QBrush, QLinearGradient
from PySide6.QtCharts import (
    QChart, QChartView, QBarSeries, QBarSet,
    QBarCategoryAxis, QValueAxis, QPieSeries,
    QPieSlice, QLegend, QBarCategoryAxis
)

from config.settings import COLORS, RESERVATION_STATES, CARD, TYPOGRAPHY
from database.db_manager import db_manager
from services.seat_service import seat_service
from widgets.stat_card import StatCard
from utils.helpers import DateTimeHelper
from utils.toast import Toast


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


class StatisticsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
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
        stats_title = SectionTitle("数据概览")
        stats_header.addWidget(stats_title)
        stats_header.addStretch()
        stats_inner_layout.addLayout(stats_header)
        
        stats_row_layout = QHBoxLayout()
        stats_row_layout.setSpacing(16)
        
        self._stat_total = StatCard("今日预约总数", "0", "📅", COLORS["primary"])
        self._stat_checkin = StatCard("今日签到成功", "0", "✅", COLORS["success"])
        self._stat_timeout = StatCard("今日超时释放", "0", "⏰", COLORS["warning"])
        self._stat_available = StatCard("当前空闲座位", "0", "🪑", COLORS["info"])
        self._stat_in_use = StatCard("当前使用中", "0", "👤", COLORS["text_secondary"])
        
        stats_row_layout.addWidget(self._stat_total)
        stats_row_layout.addWidget(self._stat_checkin)
        stats_row_layout.addWidget(self._stat_timeout)
        stats_row_layout.addWidget(self._stat_available)
        stats_row_layout.addWidget(self._stat_in_use)
        stats_row_layout.addStretch()
        
        stats_inner_layout.addLayout(stats_row_layout)
        layout.addWidget(stats_card)
        
        controls_card = CardFrame()
        controls_inner_layout = QHBoxLayout(controls_card)
        controls_inner_layout.setContentsMargins(20, 16, 20, 16)
        controls_inner_layout.setSpacing(16)
        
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
        self._date_edit.dateChanged.connect(self._on_date_changed)
        self._date_edit.setMinimumWidth(120)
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
        
        refresh_btn = QPushButton("🔄 刷新数据")
        refresh_btn.setObjectName("PrimaryBtn")
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        refresh_btn.setMinimumWidth(90)
        controls_inner_layout.addWidget(refresh_btn)
        
        layout.addWidget(controls_card)
        
        charts_row = QHBoxLayout()
        charts_row.setSpacing(20)
        
        time_chart_card = CardFrame()
        time_chart_inner = QVBoxLayout(time_chart_card)
        time_chart_inner.setContentsMargins(0, 0, 0, 0)
        time_chart_inner.setSpacing(0)
        
        time_chart_header = QHBoxLayout()
        time_chart_header.setContentsMargins(20, 16, 20, 12)
        
        time_title = SectionTitle("时段预约分布")
        time_chart_header.addWidget(time_title)
        
        time_chart_header.addStretch()
        
        time_hint = QLabel("按小时统计预约数量")
        time_hint.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        time_chart_header.addWidget(time_hint)
        
        time_chart_inner.addLayout(time_chart_header)
        
        time_separator = QFrame()
        time_separator.setFrameShape(QFrame.HLine)
        time_separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["border_color"]};
                border: none;
                max-height: 1px;
            }}
        """)
        time_chart_inner.addWidget(time_separator)
        
        time_chart_container = QWidget()
        time_chart_container.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS["bg_secondary"]};
            }}
        """)
        time_chart_container_layout = QVBoxLayout(time_chart_container)
        time_chart_container_layout.setContentsMargins(20, 16, 20, 16)
        
        self._time_chart_view = self._create_chart_view("时段分布")
        time_chart_container_layout.addWidget(self._time_chart_view, 1)
        
        time_chart_inner.addWidget(time_chart_container, 1)
        
        charts_row.addWidget(time_chart_card, 1)
        
        status_chart_card = CardFrame()
        status_chart_inner = QVBoxLayout(status_chart_card)
        status_chart_inner.setContentsMargins(0, 0, 0, 0)
        status_chart_inner.setSpacing(0)
        
        status_chart_header = QHBoxLayout()
        status_chart_header.setContentsMargins(20, 16, 20, 12)
        
        status_title = SectionTitle("预约状态分布")
        status_chart_header.addWidget(status_title)
        
        status_chart_header.addStretch()
        
        status_hint = QLabel("按状态统计占比")
        status_hint.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        status_chart_header.addWidget(status_hint)
        
        status_chart_inner.addLayout(status_chart_header)
        
        status_separator = QFrame()
        status_separator.setFrameShape(QFrame.HLine)
        status_separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["border_color"]};
                border: none;
                max-height: 1px;
            }}
        """)
        status_chart_inner.addWidget(status_separator)
        
        status_chart_container = QWidget()
        status_chart_container.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS["bg_secondary"]};
            }}
        """)
        status_chart_container_layout = QVBoxLayout(status_chart_container)
        status_chart_container_layout.setContentsMargins(20, 16, 20, 16)
        
        self._status_chart_view = self._create_chart_view("状态分布", is_pie=True)
        status_chart_container_layout.addWidget(self._status_chart_view, 1)
        
        status_chart_inner.addWidget(status_chart_container, 1)
        
        charts_row.addWidget(status_chart_card, 1)
        
        layout.addLayout(charts_row)
        
        popular_card = CardFrame()
        popular_inner = QVBoxLayout(popular_card)
        popular_inner.setContentsMargins(0, 0, 0, 0)
        popular_inner.setSpacing(0)
        
        popular_header = QHBoxLayout()
        popular_header.setContentsMargins(20, 16, 20, 12)
        
        popular_title = SectionTitle("使用率最高的座位 TOP 10")
        popular_header.addWidget(popular_title)
        
        popular_header.addStretch()
        
        popular_hint = QLabel("按历史预约次数统计")
        popular_hint.setStyleSheet(f"""
            font-size: {TYPOGRAPHY["font_size_sm"]}px;
            color: {COLORS["text_tertiary"]};
        """)
        popular_header.addWidget(popular_hint)
        
        popular_inner.addLayout(popular_header)
        
        popular_separator = QFrame()
        popular_separator.setFrameShape(QFrame.HLine)
        popular_separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["border_color"]};
                border: none;
                max-height: 1px;
            }}
        """)
        popular_inner.addWidget(popular_separator)
        
        self._popular_table = QTableWidget()
        self._popular_table.setColumnCount(4)
        self._popular_table.setHorizontalHeaderLabels(["排名", "座位编号", "分区", "预约次数"])
        self._popular_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._popular_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self._popular_table.setAlternatingRowColors(False)
        self._popular_table.verticalHeader().setDefaultSectionSize(48)
        self._popular_table.horizontalHeader().setStretchLastSection(True)
        self._popular_table.setShowGrid(False)
        self._popular_table.verticalHeader().setVisible(False)
        
        self._popular_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._popular_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self._popular_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        
        self._popular_table.setColumnWidth(0, 100)
        self._popular_table.setColumnWidth(1, 120)
        self._popular_table.setColumnWidth(2, 100)
        
        self._popular_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {COLORS["bg_primary"]};
                border: none;
                border-radius: 0px 0px {CARD["radius"]}px {CARD["radius"]}px;
                gridline-color: {COLORS["border_color_light"]};
                selection-background-color: {COLORS["primary_lighter"]};
                selection-color: {COLORS["text_primary"]};
                outline: none;
            }}
            QTableWidget::item {{
                padding: 8px 12px;
                border-bottom: 1px solid {COLORS["border_color_light"]};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS["primary_lighter"]};
                color: {COLORS["text_primary"]};
            }}
            QTableWidget::item:hover {{
                background-color: {COLORS["bg_tertiary"]};
            }}
        """)
        
        popular_inner.addWidget(self._popular_table, 1)
        
        layout.addWidget(popular_card)
    
    def _create_chart_view(self, title: str, is_pie: bool = False) -> QChartView:
        chart = QChart()
        chart.setTitle("")
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        chart.setBackgroundVisible(False)
        chart.setBackgroundRoundness(0)
        
        chart.setMargins(QMargins(0, 0, 0, 0))
        
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        chart_view.setMinimumHeight(280)
        chart_view.setBackgroundBrush(QBrush(QColor(COLORS["bg_secondary"])))
        
        chart_view.setStyleSheet(f"""
            QChartView {{
                background-color: {COLORS["bg_secondary"]};
                border: none;
                border-radius: {CARD["radius"]}px;
            }}
        """)
        
        return chart_view
    
    def _create_time_distribution_chart(self, data_dict: Dict[int, int]):
        chart = self._time_chart_view.chart()
        
        for series in chart.series():
            chart.removeSeries(series)
        
        for axis in chart.axes():
            chart.removeAxis(axis)
        
        series = QBarSeries()
        series.setBarWidth(0.6)
        
        bar_set = QBarSet("预约次数")
        bar_set.setColor(QColor(COLORS["primary"]))
        bar_set.setBorderColor(QColor(COLORS["primary"]))
        
        categories = []
        max_value = 1
        
        for hour in range(8, 23):
            categories.append(f"{hour}:00")
            count = data_dict.get(hour, 0)
            bar_set.append(count)
            max_value = max(max_value, count)
        
        series.append(bar_set)
        chart.addSeries(series)
        
        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        axis_x.setLabelsFont(QFont("Microsoft YaHei", 10))
        axis_x.setLabelsColor(QColor(COLORS["text_secondary"]))
        axis_x.setGridLineVisible(False)
        axis_x.setLinePen(QPen(QColor(COLORS["border_color"]), 1))
        
        chart.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)
        
        axis_y = QValueAxis()
        axis_y.setRange(0, max(max_value + 2, 5))
        axis_y.setLabelsFont(QFont("Microsoft YaHei", 10))
        axis_y.setLabelsColor(QColor(COLORS["text_secondary"]))
        axis_y.setLabelFormat("%d")
        axis_y.setGridLineVisible(True)
        axis_y.setGridLinePen(QPen(QColor(COLORS["border_color_light"]), 1, Qt.DashLine))
        axis_y.setLinePen(QPen(QColor(COLORS["border_color"]), 1))
        
        tick_count = min(6, max_value + 3)
        if tick_count < 2:
            tick_count = 2
        axis_y.setTickCount(tick_count)
        
        chart.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)
        
        chart.legend().setVisible(False)
        chart.setMargins(QMargins(10, 10, 10, 10))
    
    def _create_status_chart(self, status_counts: Dict[str, int]):
        chart = self._status_chart_view.chart()
        
        for series in chart.series():
            chart.removeSeries(series)
        
        for axis in chart.axes():
            chart.removeAxis(axis)
        
        series = QPieSeries()
        series.setHoleSize(0.55)
        
        status_info = {
            RESERVATION_STATES["PENDING"]: ("已预约", COLORS["warning"]),
            RESERVATION_STATES["CHECKED_IN"]: ("已签到", COLORS["primary"]),
            RESERVATION_STATES["COMPLETED"]: ("已完成", COLORS["success"]),
            RESERVATION_STATES["TIMEOUT"]: ("已超时", COLORS["danger"]),
            RESERVATION_STATES["CANCELLED"]: ("已取消", COLORS["text_secondary"]),
        }
        
        total = sum(status_counts.values())
        
        if total == 0:
            empty_slice = series.append("暂无数据", 1)
            empty_slice.setColor(QColor(COLORS["bg_tertiary"]))
            empty_slice.setLabelVisible(False)
        else:
            for status, count in status_counts.items():
                if count <= 0:
                    continue
                display, color = status_info.get(status, ("未知", COLORS["text_tertiary"]))
                percentage = count / total * 100 if total > 0 else 0
                slice_ = series.append(f"{display} ({count})", count)
                slice_.setColor(QColor(color))
                slice_.setLabelVisible(False)
                slice_.setBorderColor(QColor(COLORS["bg_secondary"]))
                slice_.setBorderWidth(2)
                if percentage > 15:
                    slice_.setExploded(True)
                    slice_.setExplodeDistanceFactor(0.1)
        
        chart.addSeries(series)
        
        legend = chart.legend()
        legend.setAlignment(Qt.AlignRight)
        legend.setMarkerShape(QLegend.MarkerShapeCircle)
        legend.setFont(QFont("Microsoft YaHei", 11))
        legend.setLabelColor(QColor(COLORS["text_secondary"]))
        legend.setBackgroundVisible(False)
        
        chart.setMargins(QMargins(10, 10, 10, 10))
    
    def _on_date_changed(self, new_date: QDate):
        self.refresh()
    
    def _go_to_today(self):
        self._date_edit.setDate(QDate.currentDate())
        self.refresh()
    
    def refresh(self):
        stats = db_manager.get_today_statistics()
        current_date = self._date_edit.date().toPython()
        
        seats_with_status = seat_service.get_all_seats_with_status()
        available = sum(1 for s in seats_with_status 
                        if s['current_status'] in ['available', 'timeout'])
        in_use = sum(1 for s in seats_with_status 
                     if s['current_status'] == 'in_use')
        
        self._stat_total.set_value(str(stats['today_total']))
        self._stat_checkin.set_value(str(stats['today_checked_in']))
        self._stat_timeout.set_value(str(stats['today_timeout']))
        self._stat_available.set_value(str(available))
        self._stat_in_use.set_value(str(in_use))
        
        self._update_time_chart(current_date)
        self._update_status_chart(current_date)
        self._update_popular_table()
    
    def _update_time_chart(self, target_date: date):
        time_data = db_manager.get_time_distribution(target_date)
        data_dict = {int(d['hour']): d['count'] for d in time_data}
        self._create_time_distribution_chart(data_dict)
    
    def _update_status_chart(self, target_date: date):
        filters = {
            'date_from': target_date.isoformat(),
            'date_to': target_date.isoformat(),
        }
        records = db_manager.get_all_reservations(filters)
        
        status_counts = {}
        for r in records:
            status = r.get('status', RESERVATION_STATES["PENDING"])
            status_counts[status] = status_counts.get(status, 0) + 1
        
        self._create_status_chart(status_counts)
    
    def _update_popular_table(self):
        popular_seats = db_manager.get_popular_seats(10)
        self._popular_table.setRowCount(0)
        
        for rank, seat in enumerate(popular_seats, 1):
            count = seat.get('reservation_count', 0)
            if count == 0:
                continue
            
            row_idx = self._popular_table.rowCount()
            self._popular_table.insertRow(row_idx)
            
            rank_widget = QWidget()
            rank_layout = QHBoxLayout(rank_widget)
            rank_layout.setContentsMargins(16, 0, 16, 0)
            rank_layout.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            
            rank_label = QLabel(f"#{rank}")
            rank_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            
            if rank <= 3:
                rank_label.setStyleSheet(f"""
                    font-size: {TYPOGRAPHY["font_size_base"]}px;
                    font-weight: 700;
                    color: {COLORS["warning"]};
                    padding: 4px 12px;
                    background-color: {COLORS["warning_lighter"]};
                    border-radius: 6px;
                """)
            else:
                rank_label.setStyleSheet(f"""
                    font-size: {TYPOGRAPHY["font_size_base"]}px;
                    color: {COLORS["text_secondary"]};
                """)
            
            rank_layout.addWidget(rank_label)
            rank_layout.addStretch()
            
            self._popular_table.setCellWidget(row_idx, 0, rank_widget)
            
            seat_num_item = QTableWidgetItem(seat.get('seat_number', ''))
            seat_num_item.setTextAlignment(Qt.AlignVCenter | Qt.AlignHCenter)
            seat_num_item.setForeground(QColor(COLORS["text_primary"]))
            seat_num_item.setFont(QFont("Microsoft YaHei", weight=QFont.Medium))
            self._popular_table.setItem(row_idx, 1, seat_num_item)
            
            zone_item = QTableWidgetItem(seat.get('zone', ''))
            zone_item.setTextAlignment(Qt.AlignVCenter | Qt.AlignHCenter)
            zone_item.setForeground(QColor(COLORS["text_secondary"]))
            self._popular_table.setItem(row_idx, 2, zone_item)
            
            count_widget = QWidget()
            count_layout = QHBoxLayout(count_widget)
            count_layout.setContentsMargins(16, 0, 16, 0)
            count_layout.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
            
            count_label = QLabel(str(count))
            count_label.setStyleSheet(f"""
                font-size: {TYPOGRAPHY["font_size_lg"]}px;
                font-weight: 700;
                color: {COLORS["primary"]};
            """)
            count_layout.addWidget(count_label)
            
            self._popular_table.setCellWidget(row_idx, 3, count_widget)
