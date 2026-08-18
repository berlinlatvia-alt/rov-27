from PyQt6.QtCore import pyqtSignal, pyqtSlot
from PyQt6.QtGui import QColor, QTextCursor
from PyQt6.QtWidgets import QCheckBox, QHBoxLayout, QTextEdit, QVBoxLayout, QWidget
from rcl_interfaces.msg import Log
from rclpy.impl.logging_severity import LoggingSeverity

from gui.gui_node import GUINode

# Dictionary linking LoggingSeverity to a QColor
# Note: UNSET and INFO are omitted so they can use the default theme text color.
SEVERITY_LEVELS_DICT = {
    LoggingSeverity.UNSET: None,
    LoggingSeverity.DEBUG: QColor(100, 100, 100),  # Lighter grey
    LoggingSeverity.INFO: None,
    LoggingSeverity.WARN: QColor(200, 200, 0),     # Brighter yellow
    LoggingSeverity.ERROR: QColor(255, 0, 0),      # Red
    LoggingSeverity.FATAL: QColor(168, 0, 0),      # Dark Red
}


class Logger(QWidget):
    """Logging widget for displaying ROS logs."""

    print_log_signal = pyqtSignal(Log)

    def __init__(self) -> None:
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Layout for severity checkboxes
        settings_layout = QHBoxLayout()
        layout.addLayout(settings_layout)

        self.checkboxes: dict[LoggingSeverity, QCheckBox] = {}
        for severity_key in SEVERITY_LEVELS_DICT:
            box = QCheckBox(severity_key.name)
            box.setChecked(True)
            self.checkboxes[severity_key] = box
            settings_layout.addWidget(box)

        self.textbox = QTextEdit()
        self.textbox.setReadOnly(True)
        self.textbox.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        layout.addWidget(self.textbox)

        self.terminal_font = self.textbox.font()
        self.terminal_font.setFamily('Courier')
        self.terminal_font.setPointSize(11)

        self.print_log_signal.connect(self.print_log)
        GUINode().create_signal_subscription(Log, '/rosout', self.print_log_signal)

    @pyqtSlot(Log)
    def print_log(self, message: Log) -> None:
        """Print message to log widget if user is viewing message's type."""
        # Message severities are 0, 10, 20, etc.
        severity_key = LoggingSeverity(message.level)
        # Make sure we've chosen to view this message type
        if not self.checkboxes[severity_key].isChecked():
            return

        self.textbox.moveCursor(QTextCursor.MoveOperation.End)
        self.textbox.setCurrentFont(self.terminal_font)
        
        color = SEVERITY_LEVELS_DICT.get(severity_key)
        if color is not None:
            self.textbox.setTextColor(color)
        else:
            from PyQt6.QtWidgets import QApplication
            self.textbox.setTextColor(QApplication.palette().text().color())
            
        self.textbox.insertPlainText(f'[{severity_key.name}]\t{message.msg}\n')
