import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

def _setup_qt_plugin_path():
    try:
        import PySide6
        pyside6_dir = Path(PySide6.__file__).parent
        plugins_dir = pyside6_dir / "plugins"
        platforms_dir = plugins_dir / "platforms"
        
        if platforms_dir.exists():
            if 'QT_QPA_PLATFORM_PLUGIN_PATH' not in os.environ:
                os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(plugins_dir)
            
            if 'QT_PLUGIN_PATH' not in os.environ:
                os.environ['QT_PLUGIN_PATH'] = str(plugins_dir)
        
        qpa_path = os.environ.get('QT_QPA_PLATFORM_PLUGIN_PATH', '')
        print(f"Qt 插件路径: {qpa_path}")
    except Exception as e:
        print(f"设置 Qt 插件路径时出错: {e}")

_setup_qt_plugin_path()

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QFont

from config.settings import APP_TITLE
from database.db_manager import db_manager
from views.main_window import MainWindow
from services.sample_data import SampleDataGenerator
from services.seat_service import seat_service


def check_first_run() -> bool:
    from config.settings import DB_PATH
    
    if not DB_PATH.exists():
        return True
    
    try:
        seats = db_manager.get_all_seats()
        return len(seats) == 0
    except Exception:
        return True
    
    return False


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_TITLE)
    app.setStyle("Fusion")
    
    font = QFont("Microsoft YaHei", 9)
    app.setFont(font)
    
    try:
        db_manager.init_database()
    except Exception as e:
        error_msg = QMessageBox()
        error_msg.setIcon(QMessageBox.Critical)
        error_msg.setWindowTitle("数据库错误")
        error_msg.setText(f"无法初始化数据库：\n{str(e)}")
        error_msg.exec()
        return 1
    
    try:
        first_run = check_first_run()
        if first_run:
            SampleDataGenerator.generate_all()
    except Exception as e:
        print(f"生成示例数据失败: {e}")
    
    try:
        seat_service.process_timeouts()
        seat_service.process_completed()
    except Exception as e:
        print(f"状态处理失败: {e}")
    
    window = MainWindow()
    window.show()
    
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
