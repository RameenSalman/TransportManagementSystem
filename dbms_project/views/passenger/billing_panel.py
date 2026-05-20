from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame, QGridLayout, QMessageBox
from views.common import TablePage
from database.db_handler import DatabaseHandler
from services.payment_service import PaymentService

class BillingPanelPage(TablePage):
    def __init__(self, username):
        self.username = username
        self.db = DatabaseHandler()
        self.service = PaymentService()
        
        # Get passenger details
        self.p_id = self.db.execute_scalar("SELECT p.id FROM passengers p JOIN users u ON p.user_id = u.id WHERE u.username = ?", (self.username,))
        self.balance = self.db.execute_scalar("SELECT ISNULL(outstanding_balance, 0) FROM passengers WHERE id = ?", (self.p_id,))
        
        columns = ['ID', 'Amount', 'Period', 'Due Date', 'Status']
        status = self.service.get_passenger_billing_status(self.p_id)
        rows = status['outstanding_fees']
        
        super().__init__('Billing & Payments', 'View your invoices and outstanding balance', columns, rows)

        # Balance Card
        balance_card = QFrame()
        balance_card.setObjectName('StatCard')
        balance_card.setFixedHeight(100)
        bal_layout = QVBoxLayout(balance_card)
        
        bal_title = QLabel('Outstanding Balance')
        bal_title.setStyleSheet('color: #636E72; font-size: 10pt;')
        self.bal_val = QLabel(f"${self.balance:,.2f}")
        self.bal_val.setStyleSheet('color: #D63031; font-size: 20pt; font-weight: bold;')
        
        bal_layout.addWidget(bal_title)
        bal_layout.addWidget(self.bal_val)
        
        self.layout().insertWidget(1, balance_card)

        # Action Button
        btn_layout = QHBoxLayout()
        pay_btn = QPushButton('Clear Outstanding Balance')
        pay_btn.clicked.connect(self.simulate_payment)
        btn_layout.addWidget(pay_btn)
        btn_layout.addStretch()
        self.layout().addLayout(btn_layout)

    def simulate_payment(self):
        if self.balance <= 0:
            QMessageBox.information(self, 'No Balance', 'You have no outstanding balance to pay.')
            return
            
        try:
            # For simulation, we pay the entire balance
            self.service.process_payment(self.p_id, self.balance, 'Payment of outstanding balance')
            # Also mark all unpaid fees as Paid
            self.db.execute_query("UPDATE transport_fees SET status = 'Paid' WHERE passenger_id = ? AND status = 'Unpaid'", (self.p_id,))
            QMessageBox.information(self, 'Success', 'Payment processed successfully.')
            self.refresh()
        except Exception as e:
            QMessageBox.critical(self, 'Error', str(e))

    def refresh(self):
        status = self.service.get_passenger_billing_status(self.p_id)
        self.update_table(status['outstanding_fees'])
        self.balance = self.db.execute_scalar("SELECT ISNULL(outstanding_balance, 0) FROM passengers WHERE id = ?", (self.p_id,))
        self.bal_val.setText(f"${self.balance:,.2f}")
