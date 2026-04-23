from datetime import datetime, date, time, timedelta
from typing import Dict, List, Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QComboBox, QDateEdit, QGroupBox,
    QAbstractItemView, QGridLayout, QScrollArea,
    QSizePolicy
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor, QPainter, QPen, QBrush
from PySide6.QtCharts import (
    QChart, QChartView, QBarSeries, QBarSet,
    QBarCategoryAxis, QValueAxis, QPieSeries,
    QPieSlice, QLegend
)

from config.settings import COLORS, RESERVATION_STATES
from database.db_manager import db_manager
from services.seat_service import seat_service
from widgets.stat_card import StatCard
from utils.helpers import DateTimeHelper
from utils.toast import Toast


class StatisticsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self.refresh()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)
        
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        self._stat_total = StatCard("今日预约总数", "0", "📅", COLORS["primary"])
        self._stat_checkin = StatCard("今日签到成功", "0", "✅", COLORS["success"])
        self._stat_timeout = StatCard("今日超时释放", "0", "⏰", COLORS["warning"])
        self._stat_available = StatCard("当前空闲座位", "0", "🪑", COLORS["info"])
        self._stat_in_use = StatCard("当前使用中", "0", "👤", COLORS["text_secondary"])
        
        stats_layout.addWidget(self._stat_total)
        stats_layout.addWidget(self._stat_checkin)
        stats_layout.addWidget(self._stat_timeout)
        stats_layout.addWidget(self._stat_available)
        stats_layout.addWidget(self._stat_in_use)
        stats_layout.addStretch()
        
        layout.addLayout(stats_layout)
        
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(16)
        
        date_label = QLabel("查看日期：")
        date_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        controls_layout.addWidget(date_label)
        
        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDate(QDate.currentDate())
        self._date_edit.setDisplayFormat("yyyy-MM-dd")
        self._date_edit.dateChanged.connect(self._on_date_changed)
        controls_layout.addWidget(self._date_edit)
        
        today_btn = QPushButton("今天")
        today_btn.setObjectName("SmallBtn")
        today_btn.setCursor(Qt.PointingHandCursor)
        today_btn.clicked.connect(self._go_to_today)
        controls_layout.addWidget(today_btn)
        
        controls_layout.addStretch()
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setObjectName("PrimaryBtn")
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        controls_layout.addWidget(refresh_btn)
        
        layout.addLayout(controls_layout)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("ContentContainer")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(20)
        
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(16)
        
        self._time_chart_view = self._create_time_distribution_chart()
        self._status_chart_view = self._create_status_chart()
        
        charts_layout.addWidget(self._time_chart_view, 1)
        charts_layout.addWidget(self._status_chart_view, 1)
        
        content_layout.addLayout(charts_layout)
        
        popular_group = QGroupBox("使用率最高的座位 (TOP 10)")
        popular_group.setStyleSheet(f"""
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
        
        popular_layout = QVBoxLayout(popular_group)
        popular_layout.setContentsMargins(20, 20, 20, 20)
        
        self._popular_table = QTableWidget()
        self._popular_table.setColumnCount(4)
        self._popular_table.setHorizontalHeaderLabels(["排名", "座位编号", "分区", "预约次数"])
        self._popular_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._popular_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self._popular_table.setAlternatingRowColors(True)
        self._popular_table.verticalHeader().setDefaultSectionSize(40)
        self._popular_table.horizontalHeader().setStretchLastSection(True)
        
        self._popular_table.setColumnWidth(0, 60)
        self._popular_table.setColumnWidth(1, 100)
        self._popular_table.setColumnWidth(2, 100)
        
        popular_layout.addWidget(self._popular_table)
        content_layout.addWidget(popular_group)
        
        content_layout.addStretch()
        scroll.setWidget(content)
        
        layout.addWidget(scroll, 1)
    
    def _create_time_distribution_chart(self) -> QChartView:
        chart = QChart()
        chart.setTitle("时段预约分布")
        chart.setTitleFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        series = QBarSeries()
        
        bar_set = QBarSet("预约次数")
        bar_set.setColor(QColor(COLORS["primary"]))
        
        categories = []
        for hour in range(8, 23):
            categories.append(f"{hour}:00")
            bar_set.append(0)
        
        series.append(bar_set)
        chart.addSeries(series)
        
        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        axis_x.setLabelsFont(QFont("Microsoft YaHei", 9))
        chart.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)
        
        axis_y = QValueAxis()
        axis_y.setRange(0, 10)
        axis_y.setLabelsFont(QFont("Microsoft YaHei", 9))
        axis_y.setLabelFormat("%d")
        axis_y.setTickCount(6)
        chart.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)
        
        chart.legend().setVisible(False)
        chart.setBackgroundRoundness(12)
        
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        chart_view.setMinimumHeight(300)
        chart_view.setStyleSheet(f"""
            QChartView {{
                background-color: {COLORS["bg_primary"]};
                border: 1px solid {COLORS["border_color"]};
                border-radius: 12px;
            }}
        """)
        
        return chart_view
    
    def _create_status_chart(self) -> QChartView:
        chart = QChart()
        chart.setTitle("预约状态分布")
        chart.setTitleFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        series = QPieSeries()
        series.setHoleSize(0.4)
        
        chart.addSeries(series)
        chart.legend().setAlignment(Qt.AlignRight)
        chart.legend().setFont(QFont("Microsoft YaHei", 10))
        chart.setBackgroundRoundness(12)
        
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        chart_view.setMinimumHeight(300)
        chart_view.setStyleSheet(f"""
            QChartView {{
                background-color: {COLORS["bg_primary"]};
                border: 1px solid {COLORS["border_color"]};
                border-radius: 12px;
            }}
        """)
        
        return chart_view
    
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
        
        chart = self._time_chart_view.chart()
        series = chart.series()[0] if chart.series() else None
        
        if series and isinstance(series, QBarSeries):
            bar_set = series.barSets()[0]
            bar_set.remove(0, bar_set.count())
            
            max_value = 1
            for hour in range(8, 23):
                count = data_dict.get(hour, 0)
                bar_set.append(count)
                max_value = max(max_value, count)
            
            for axis in chart.axes(Qt.Vertical):
                if isinstance(axis, QValueAxis):
                    axis.setRange(0, max(max_value + 2, 5))
                    tick_count = min(6, max_value + 3)
                    axis.setTickCount(tick_count)
    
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
        
        chart = self._status_chart_view.chart()
        
        for series in chart.series():
            chart.removeSeries(series)
        
        series = QPieSeries()
        series.setHoleSize(0.4)
        
        status_info = {
            RESERVATION_STATES["PENDING"]: ("已预约", COLORS["warning"]),
            RESERVATION_STATES["CHECKED_IN"]: ("已签到", COLORS["primary"]),
            RESERVATION_STATES["COMPLETED"]: ("已完成", COLORS["success"]),
            RESERVATION_STATES["TIMEOUT"]: ("已超时", COLORS["danger"]),
            RESERVATION_STATES["CANCELLED"]: ("已取消", COLORS["text_secondary"]),
        }
        
        total = sum(status_counts.values())
        
        for status, count in status_counts.items():
            if count <= 0:
                continue
            display, color = status_info.get(status, ("未知", COLORS["text_tertiary"]))
            percentage = count / total * 100 if total > 0 else 0
            slice_ = series.append(f"{display} ({count})", count)
            slice_.setColor(QColor(color))
            slice_.setLabelVisible(False)
            if percentage > 15:
                slice_.setExploded(True)
        
        if not series.slices():
            empty_slice = series.append("暂无数据", 1)
            empty_slice.setColor(QColor(COLORS["bg_tertiary"]))
        
        chart.addSeries(series)
        chart.legend().setAlignment(Qt.AlignRight)
    
    def _update_popular_table(self):
        popular_seats = db_manager.get_popular_seats(10)
        self._popular_table.setRowCount(0)
        
        for rank, seat in enumerate(popular_seats, 1):
            count = seat.get('reservation_count', 0)
            if count == 0:
                continue
            
            row_idx = self._popular_table.rowCount()
            self._popular_table.insertRow(row_idx)
            
            rank_item = QTableWidgetItem(f"#{rank}")
            rank_item.setTextAlignment(Qt.AlignCenter)
            if rank <= 3:
                rank_item.setForeground(QColor(COLORS["warning"]))
                rank_item.setFont(QFont("Microsoft YaHei", weight=QFont.Bold))
            self._popular_table.setItem(row_idx, 0, rank_item)
            
            seat_num = QTableWidgetItem(seat.get('seat_number', ''))
            seat_num.setTextAlignment(Qt.AlignCenter)
            self._popular_table.setItem(row_idx, 1, seat_num)
            
            zone = QTableWidgetItem(seat.get('zone', ''))
            zone.setTextAlignment(Qt.AlignCenter)
            self._popular_table.setItem(row_idx, 2, zone)
            
            count_item = QTableWidgetItem(str(count))
            count_item.setTextAlignment(Qt.AlignCenter)
            self._popular_table.setItem(row_idx, 3, count_item)
