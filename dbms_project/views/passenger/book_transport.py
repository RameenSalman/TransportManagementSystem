from PyQt5.QtWidgets import QHBoxLayout, QPushButton, QMessageBox, QDialog, QVBoxLayout, QLabel
from views.common import TablePage
from models.assignment_model import AssignmentModel
from services.assignment_service import AssignmentService
from database.db_handler import DatabaseHandler

class BookTransportPage(TablePage):
    def __init__(self, username):
        self.username = username
        self.db = DatabaseHandler()
        self.service = AssignmentService()
        self.assignment_model = AssignmentModel()
        
        columns = ['ID', 'Vehicle', 'Driver', 'Route', 'Start Date']
        rows = self.assignment_model.get_active_assignments()
        super().__init__('Book Transport', 'Reserve a seat on an active transport route', columns, rows)

        btn_layout = QHBoxLayout()
        book_btn = QPushButton('Confirm Booking')
        book_btn.clicked.connect(self.process_booking)
        
        btn_layout.addWidget(book_btn)
        btn_layout.addStretch()
        self.layout().addLayout(btn_layout)

    def process_booking(self):
        row = self.table.currentRow()
        if row < 0: return
        a_id = int(self.table.item(row, 0).text())
        
        # Get passenger ID
        p_id = self.db.execute_scalar("SELECT p.id FROM passengers p JOIN users u ON p.user_id = u.id WHERE u.username = ?", (self.username,))
        
        try:
            self.service.allocate_passenger(a_id, p_id)
            QMessageBox.information(self, 'Booked', 'Seat reserved successfully. Your monthly fee will be updated.')
        except Exception as e:
            QMessageBox.critical(self, 'Booking Error', str(e))
