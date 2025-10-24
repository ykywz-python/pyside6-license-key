from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton
)

class MainView(QMainWindow):

    def setup_ui(self):
        self.central_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignCenter)

        self.status_label = QLabel("Please enter your license key.")
        self.status_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.status_label)

        # Create a container widget and layout for the machine ID section
        self.machine_id_widget = QWidget()
        machine_id_layout = QHBoxLayout(self.machine_id_widget)
        machine_id_layout.setAlignment(Qt.AlignCenter)
        machine_id_layout.setContentsMargins(0, 0, 0, 0)

        self.machine_id_label = QLabel()
        self.machine_id_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        machine_id_layout.addWidget(self.machine_id_label)
        self.copy_machine_id_button = QPushButton("Copy")
        machine_id_layout.addWidget(self.copy_machine_id_button)
        main_layout.addWidget(self.machine_id_widget)

        self.license_input = QLineEdit()
        main_layout.addWidget(self.license_input)

        self.activate_button = QPushButton('Activate')
        main_layout.addWidget(self.activate_button)

        self.deactivate_button = QPushButton('Deactivate License')
        main_layout.addWidget(self.deactivate_button)

        self.central_widget.setObjectName('central')
        self.central_widget.setStyleSheet("""
        QFrame#central {
            background: #e45b24;
        }
        """)
        self.central_widget.setLayout(main_layout)
        self.setCentralWidget(self.central_widget)