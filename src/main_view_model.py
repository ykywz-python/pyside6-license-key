from datetime import datetime
import os

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from src import license_manager
from src.main_view import MainView


class MainViewModel(MainView):

    def __init__(self, app):
        super().__init__()
        self.app = app

        # Initial windows
        self.setWindowTitle("License Activation")
        self.resize(300, 300)
        
        self.init_ui()
        self.check_license()

    def init_ui(self):
        self.setup_ui()

        # Signal
        self.activate_button.clicked.connect(self.on_activate_clicked)
        self.deactivate_button.clicked.connect(self.on_deactivate_clicked)
        self.copy_machine_id_button.clicked.connect(self.on_copy_machine_id_clicked)
    
    def check_license(self):
        """Check for a saved license on startup."""
        saved_key = license_manager.load_license()

        try:
            current_time = license_manager.get_trusted_time()
            current_machine_id = license_manager.get_machine_id()

            if saved_key:
                if license_manager.validate_key(saved_key, current_machine_id):
                    self.unlock_app(saved_key)
                else:
                    # Saved key exists but is invalid (e.g., expired, wrong machine, or malformed)
                    self.lock_app()
                    license_type = license_manager.get_license_type(saved_key)
                    expiry_status_text = ""
                    expiry_date = license_manager.get_key_expiry(saved_key)

                    if expiry_date == "LIFETIME":
                        expiry_status_text = " (Lifetime)"
                    elif expiry_date and expiry_date < current_time:
                        expiry_status_text = f" (Expired on {expiry_date.strftime('%Y-%m-%d %H:%M')})"
                    
                    type_display = f"{license_type} " if license_type else ""
                    self.status_label.setText(f"Your {type_display}license is invalid or {expiry_status_text.strip()}.")
                    self.status_label.setStyleSheet("color: red;")
            else:
                self.lock_app()
        except ValueError as e:
            # This catches the clock tampering error
            self.lock_app()
            self.status_label.setText(str(e))
            self.status_label.setStyleSheet("color: red;")
            self.activate_button.setEnabled(False) # Disable activation if clock is wrong

    def on_activate_clicked(self):
        """Handle the license activation button click."""
        key = self.license_input.text()
        current_machine_id = license_manager.get_machine_id()

        if license_manager.validate_key(key, current_machine_id):
            license_manager.save_license(key)
            self.unlock_app(key)
        else:
            self.status_label.setText("Invalid license key.")
            self.status_label.setStyleSheet("color: red;")

    def on_deactivate_clicked(self):
        """Handles deactivation by deleting the license and locking the app."""
        license_manager.delete_license()
        self.lock_app()
        self.status_label.setText("License deactivated. Please enter a key.")
        self.status_label.setStyleSheet("color: black;") # Reset color

    def on_copy_machine_id_clicked(self):
        """Copies the machine ID to the clipboard."""
        # 1. Copy to clipboard
        clipboard = QApplication.clipboard()
        machine_id = license_manager.get_machine_id()
        clipboard.setText(machine_id)

        # 2. Provide visual feedback
        self.copy_machine_id_button.setText("Copied!")
        self.copy_machine_id_button.setEnabled(False)

        # 3. Revert the button text after 1.5 seconds
        QTimer.singleShot(1500, self.revert_copy_button_text)

    def revert_copy_button_text(self):
        """Reverts the copy button text and re-enables it."""
        self.copy_machine_id_button.setText("Copy")
        self.copy_machine_id_button.setEnabled(True)

    def unlock_app(self, license_key: str):
        """Unlock the application and show the main functionality."""
        license_type = license_manager.get_license_type(license_key)
        expiry_date = license_manager.get_key_expiry(license_key)
        
        expiry_display = ""
        if expiry_date == "LIFETIME":
            expiry_display = " (Lifetime)"
        elif isinstance(expiry_date, datetime):
            expiry_display = f" until: {expiry_date.strftime('%Y-%m-%d %H:%M')}"

        self.setWindowTitle(f"Application Unlocked! ({license_type.capitalize()} License)")
        self.status_label.setText(f"License active{expiry_display}")
        self.status_label.setStyleSheet("color: green;")
        self.license_input.hide()
        self.machine_id_widget.hide()
        self.activate_button.hide()
        self.deactivate_button.show()

    def lock_app(self):
        """Lock the application, asking for a license."""
        self.setWindowTitle("License Activation")
        current_machine_id = license_manager.get_machine_id()
        self.machine_id_label.setText(f"Your Machine ID: {current_machine_id}")
        self.status_label.setText("Please enter your license key.")
        self.license_input.show()
        self.license_input.clear()
        self.machine_id_widget.show()
        self.activate_button.show()
        self.activate_button.setText("Activate")
        self.deactivate_button.hide()