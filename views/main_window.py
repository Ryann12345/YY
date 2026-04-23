from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QButtonGroup, QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QFont, QIcon, QAction

from config.settings import APP_TITLE, WINDOW_SIZE, COLORS
from config.theme import MAIN_STYLE
from views.seat_view import SeatView
from views.records_page import RecordsPage
from views.admin_page import AdminPage
from views.statistics_page import StatisticsPage
from services.seat_service import seat_service
from database.db_manager import db_manager


class NavButton(QPushButton):
    def __init__(self, text: str, icon_text: str = "", parent=None):
        super().__init__(parent)
        self.setText(f"  {icon_text}  {text}")
        self.setObjectName("NavButton")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(48)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle(APP_TITLE)
        self.setMinimumSize(WINDOW_SIZE["min_width"], WINDOW_SIZE["min_height"])
        self.resize(WINDOW_SIZE["width"], WINDOW_SIZE["height"])
        
        self._init_ui()
        self._init_timer()
        self._apply_style()
        self._center_window()
    
    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self._nav_panel = self._create_nav_panel()
        main_layout.addWidget(self._nav_panel)
        
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        self._top_bar = self._create_top_bar()
        content_layout.addWidget(self._top_bar)
        
        self._stacked_widget = QStackedWidget()
        self._stacked_widget.setObjectName("ContentContainer")
        
        self._seat_view = SeatView()
        self._records_page = RecordsPage()
        self._admin_page = AdminPage()
        self._statistics_page = StatisticsPage()
        
        self._stacked_widget.addWidget(self._seat_view)
        self._stacked_widget.addWidget(self._records_page)
        self._stacked_widget.addWidget(self._statistics_page)
        self._stacked_widget.addWidget(self._admin_page)
        
        content_layout.addWidget(self._stacked_widget)
        main_layout.addWidget(content_container, 1)
        
        self._nav_group.buttonClicked.connect(self._on_nav_clicked)
    
    def _create_nav_panel(self) -> QFrame:
        nav_panel = QFrame()
        nav_panel.setObjectName("NavPanel")
        nav_panel.setFixedWidth(220)
        
        layout = QVBoxLayout(nav_panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        logo_label = QLabel(APP_TITLE)
        logo_label.setObjectName("LogoLabel")
        logo_label.setWordWrap(True)
        logo_label.setAlignment(Qt.AlignVCenter)
        layout.addWidget(logo_label)
        
        layout.addSpacing(10)
        
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        
        nav_items = [
            ("座位预约", "🪑", 0),
            ("预约记录", "📋", 1),
            ("统计分析", "📊", 2),
            ("管理后台", "⚙️", 3),
        ]
        
        self._nav_buttons = []
        for text, icon, index in nav_items:
            btn = NavButton(text, icon)
            btn.setProperty("page_index", index)
            self._nav_group.addButton(btn)
            layout.addWidget(btn)
            self._nav_buttons.append(btn)
        
        if self._nav_buttons:
            self._nav_buttons[0].setChecked(True)
        
        layout.addStretch()
        
        version_label = QLabel("版本 1.0.0")
        version_label.setObjectName("VersionLabel")
        layout.addWidget(version_label)
        
        return nav_panel
    
    def _create_top_bar(self) -> QFrame:
        top_bar = QFrame()
        top_bar.setObjectName("TopPanel")
        top_bar.setMinimumHeight(60)
        top_bar.setMaximumHeight(60)
        
        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(32, 0, 32, 0)
        layout.setSpacing(16)
        
        self._page_title = QLabel("座位预约")
        self._page_title.setObjectName("TitleLabel")
        layout.addWidget(self._page_title)
        
        layout.addStretch()
        
        self._refresh_btn = QPushButton("刷新状态")
        self._refresh_btn.setObjectName("SecondaryBtn")
        self._refresh_btn.setCursor(Qt.PointingHandCursor)
        self._refresh_btn.clicked.connect(self._refresh_current_page)
        layout.addWidget(self._refresh_btn)
        
        self._time_label = QLabel()
        self._time_label.setObjectName("DateTimeLabel")
        self._time_label.setMinimumWidth(180)
        self._time_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(self._time_label)
        
        return top_bar
    
    def _apply_style(self):
        self.setStyleSheet(MAIN_STYLE)
    
    def _init_timer(self):
        self._time_timer = QTimer(self)
        self._time_timer.timeout.connect(self._update_time)
        self._time_timer.start(1000)
        self._update_time()
        
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._auto_refresh)
        self._refresh_timer.start(30000)
    
    def _update_time(self):
        from datetime import datetime
        now = datetime.now()
        time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        self._time_label.setText(time_str)
    
    def _auto_refresh(self):
        seat_service.process_timeouts()
        seat_service.process_completed()
        
        current_index = self._stacked_widget.currentIndex()
        if current_index == 0:
            self._seat_view.refresh()
        elif current_index == 2:
            self._statistics_page.refresh()
    
    def _refresh_current_page(self):
        seat_service.process_timeouts()
        seat_service.process_completed()
        
        current_index = self._stacked_widget.currentIndex()
        if current_index == 0:
            self._seat_view.refresh()
        elif current_index == 1:
            self._records_page.refresh()
        elif current_index == 2:
            self._statistics_page.refresh()
        elif current_index == 3:
            self._admin_page.refresh()
        
        from utils.toast import Toast
        Toast.success(self, "数据已刷新")
    
    def _on_nav_clicked(self, button):
        index = button.property("page_index")
        self._stacked_widget.setCurrentIndex(index)
        
        titles = ["座位预约", "预约记录", "统计分析", "管理后台"]
        if 0 <= index < len(titles):
            self._page_title.setText(titles[index])
    
    def _center_window(self):
        from PySide6.QtGui import QScreen
        from PySide6.QtWidgets import QApplication
        
        screen = QApplication.primaryScreen()
        if screen:
            screen_geometry = screen.availableGeometry()
            window_geometry = self.frameGeometry()
            window_geometry.moveCenter(screen_geometry.center())
            self.move(window_geometry.topLeft())
    
    def closeEvent(self, event):
        self._time_timer.stop()
        self._refresh_timer.stop()
        db_manager.close_connection()
        super().closeEvent(event)
