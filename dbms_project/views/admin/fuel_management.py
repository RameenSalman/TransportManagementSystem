from PyQt5.QtWidgets import QHBoxLayout, QPushButton, QMessageBox, QLineEdit, QComboBox
from views.common import TablePage, EnterpriseDialog
from database.db_handler import DatabaseHandler

class FuelDialog(EnterpriseDialog):
    def __init__(self, parent=None, vehicles=[]):
        super().__init__('Refill Record', parent)
        self.vehicle_cb = QComboBox()
        for v in vehicles:
            self.vehicle_cb.addItem(v[1], v[0])
            
        self.liters_in = QLineEdit()
        self.cost_in = QLineEdit()
        self.odom_in = QLineEdit()
        
        self.form_layout.addRow('Vehicle', self.vehicle_cb)
        self.form_layout.addRow('Liters', self.liters_in)
        self.form_layout.addRow('Total Cost', self.cost_in)
        self.form_layout.addRow('Odometer Reading', self.odom_in)
        self.add_buttons()

    def get_data(self):
        return (
            self.vehicle_cb.currentData(),
            float(self.liters_in.text() or 0),
            float(self.cost_in.text() or 0),
            int(self.odom_in.text() or 0)
        )

class FuelManagementPage(TablePage):
    def __init__(self):
        self.db = DatabaseHandler()
        columns = ['ID', 'Vehicle', 'Date', 'Liters', 'Cost', 'Odometer']
        rows = self._get_logs()
        super().__init__('Fuel Management', 'Track fuel consumption and refill costs', columns, rows)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton('Log Refill')
        add_btn.clicked.connect(self.add_log)
        btn_layout.addWidget(add_btn)
        btn_layout.addStretch()
        self.layout().addLayout(btn_layout)

    def _get_logs(self):
        return self.db.execute_query(
            "SELECT f.id, v.plate_number, f.log_date, f.liters, f.cost, f.odometer "
            "FROM fuel_logs f JOIN vehicles v ON f.vehicle_id = v.id ORDER BY f.log_date DESC",
            fetch=True
        )

    def add_log(self):
        vehicles = self.db.execute_query("SELECT id, plate_number FROM vehicles", fetch=True)
        dlg = FuelDialog(self, vehicles)
        if dlg.exec_():
            try:
                self.db.execute_query(
                    "INSERT INTO fuel_logs (vehicle_id, liters, cost, odometer) VALUES (?, ?, ?, ?)",
                    dlg.get_data()
                )
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, 'Error', str(e))

    def refresh(self):
        self.update_table(self._get_logs())
