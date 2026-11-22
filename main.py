import sys
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import QTimer
from front.logo import Logo
from src.auth.auth_manager import AuthManager, has_any_company
from src.auth.log_session import Session
from src.export_pdf.pdf_maker import PDFMaker
from src.router import Router
from src.info_manager import InfoManager
from front.main_window import MainWindow
from front.login_window import LogInWindow
from front.ui.theme_manager import ThemeManager
from front.pages.welcome_setup_dialog import WelcomeSetupDialog


class App(QApplication):
    def __init__(self):
        super().__init__(sys.argv)
        self.theme_manager = ThemeManager()
        self.theme_manager.apply_saved()
        self.can_start = True

        self._back()
        self._front()
        self._connect()
        self._start()

        self.router.logout.connect(self._restart)


    def _back(self):
        self.router = Router()
        self.auth = AuthManager()
        self.session = Session()
        self.info_manager = InfoManager()
        self.pdf_maker = PDFMaker()

        #self.router.login_ok.connect(self._on_login)


    def _front(self):
        self.logo = Logo()
        self.main_window = MainWindow()
        self.login_window = LogInWindow(self.logo)


    def _connect(self):
        self.login_window.rejected.connect(self.quit)


    def _start(self):
        if not has_any_company():
            self._show_welcome_setup()

        else:    
            self.logo.start_loading()
            QTimer.singleShot(1000, self._open_main_window)
            
    '''
        else:
            if not Session().is_logged_in():
                self.logo.show()
                QTimer.singleShot(1000, lambda: self.logo.start_animation(15))
                QTimer.singleShot(1500, self._show_login)
    '''

    def _show_welcome_setup(self):
        self.logo.show()
        self.logo.set_blur(15)

        dialog = WelcomeSetupDialog(self.logo)
        result = dialog.exec()

        self.logo.close()

        if result == QDialog.DialogCode.Accepted:
            self._start()

        else:
            self.can_start = False


    def _restart(self):
        self.main_window.hide()
        self._start()


    '''def _show_login(self):
        login_result = self.login_window.exec()

        if login_result == QDialog.DialogCode.Rejected:
            self.can_start = False


    def _on_login(self, user_data: dict):
        self.logo.set_blur(0)
        self.logo.start_loading()
        QTimer.singleShot(1000, self._open_main_window)'''


    def _open_main_window(self):
        self.logo.stop_loading()
        self.main_window.showMaximized()
        self.logo.close()


if __name__ == "__main__":
    app = App()
    if app.can_start:
        sys.exit(app.exec())

    else:
        sys.exit(0)