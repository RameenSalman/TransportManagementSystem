from PyQt5.QtWidgets import QHBoxLayout, QPushButton, QMessageBox, QLineEdit, QComboBox
from views.common import TablePage, EnterpriseDialog
from models.driver_model import DriverModel

class DriverDialog(EnterpriseDialog):
    def __init__(self, parent=None, driver=None):
        super().__init__('Driver Details', parent)
        self.driver = driver
        
        self.name_in = QLineEdit(driver[1] if driver else "")
        self.lic_in = QLineEdit(driver[2] if driver else "")
        self.phone_in = QLineEdit(driver[3] if driver else "")
        self.status_in = QComboBox()
        self.status_in.addItems(['Available', 'On Trip', 'On Leave', 'Inactive'])
        if driver: self.status_in.setCurrentText(driver[4])
        
        self.form_layout.addRow('Full Name', self.name_in)
        self.form_layout.addRow('License Number', self.lic_in)
        self.form_layout.addRow('Phone Number', self.phone_in)
        self.form_layout.addRow('Status', self.status_in)
        self.add_buttons()

    def get_data(self):
        return (
            self.name_in.text(), self.lic_in.text(), self.phone_in.text(),
            self.status_in.currentText(), None # Vehicle ID handled by assignment
        )

class DriverManagementPage(TablePage):
    def __init__(self):
        self.model = DriverModel()
        columns = ['ID', 'Name', 'License', 'Phone', 'Status']
        rows = self.model.get_all()
        # Filter for display
        display_rows = [r[:5] for r in rows]
        super().__init__('Driver Management', 'Manage driver records and certification status', columns, display_rows)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton('Add Driver')
        add_btn.clicked.connect(self.add_driver)
        
        edit_btn = QPushButton('Edit Selection')
        edit_btn.setObjectName('secondaryBtn')
        edit_btn.clicked.connect(self.edit_driver)
        
        del_btn = QPushButton('Remove')
        del_btn.setObjectName('dangerBtn')
        del_btn.clicked.connect(self.delete_driver)
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(del_btn)
        btn_layout.addStretch()
        self.layout().addLayout(btn_layout)

    def add_driver(self):
        dlg = DriverDialog(self)
        if dlg.exec_():
            try:
                self.model.create(*dlg.get_data())
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, 'Error', str(e))

    def edit_driver(self):
        row_idx = self.table.currentRow()
        if row_idx < 0: return
        d_id = int(self.table.item(row_idx, 0).text())
        # We need a proper get_by_id for driver, but for now we find it in the rows
        rows = self.model.get_all()
        driver = next((r for r in rows if r[0] == d_id), None)
        
        dlg = DriverDialog(self, driver)
        if dlg.exec_():
            try:
                self.model.update(d_id, *dlg.get_data())
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, 'Error', str(e))

    def delete_driver(self):
        row_idx = self.table.currentRow()
        if row_idx < 0: return
        d_id = int(self.table.item(row_idx, 0).text())
        if QMessageBox.question(self, 'Confirm', 'Delete this driver record? (This will fail if they have history)') == QMessageBox.Yes:
            try:
                self.model.delete(d_id)
                self.refresh()
            except Exception as e:
                QMessageBox.critical(
                    self, 'Dependency Error', 
                    'This driver cannot be deleted because they are linked to existing assignments, schedules, or tracking logs.\n\n'
                    'Recommended Action: Use "Edit Selection" to set their status to "Inactive" instead to preserve audit history.'
                )

    def refresh(self):
        rows = self.model.get_all()
        display_rows = [r[:5] for r in rows]
        self.update_table(display_rows)
