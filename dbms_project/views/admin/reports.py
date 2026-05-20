from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame, QHBoxLayout, QComboBox
from PyQt5.QtCore import Qt
from database.db_handler import DatabaseHandler

class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DatabaseHandler()
        self.metric_labels = {}
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header = QVBoxLayout()
        title = QLabel('System Reports')
        title.setObjectName('PageTitle')
        subtitle = QLabel('Comprehensive metrics and operational analytics')
        subtitle.setObjectName('PageSubtitle')
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        # Vehicle Filter
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel('Filter by Vehicle:'))
        self.vehicle_cb = QComboBox()
        self.vehicle_cb.addItem('All Vehicles', None)
        self._load_vehicles()
        self.vehicle_cb.currentIndexChanged.connect(self.update_metrics)
        filter_layout.addWidget(self.vehicle_cb)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # Metrics Container
        self.metrics_container = QVBoxLayout()
        layout.addLayout(self.metrics_container)

        self.update_metrics()
        layout.addStretch()

    def _load_vehicles(self):
        vehicles = self.db.execute_query("SELECT id, plate_number FROM vehicles", fetch=True)
        for v_id, plate in vehicles:
            self.vehicle_cb.addItem(plate, v_id)

    def update_metrics(self):
        # Clear existing metrics
        while self.metrics_container.count():
            item = self.metrics_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        v_id = self.vehicle_cb.currentData()
        
        where_clause = f" WHERE a.vehicle_id = {v_id}" if v_id else ""
        where_clause_fuel = f" WHERE vehicle_id = {v_id}" if v_id else ""
        where_clause_maint = f" WHERE vehicle_id = {v_id}" if v_id else ""

        metrics = [
            ('Total Distance Covered', f"SELECT ISNULL(SUM(distance_km), 0) FROM routes r JOIN assignments a ON r.id = a.route_id{where_clause}", "km"),
            ('Average Fuel Efficiency', f"SELECT ISNULL(AVG(odometer / NULLIF(liters, 0)), 0) FROM fuel_logs{where_clause_fuel}", "km/L"),
            ('Maintenance Completion Rate', f"SELECT CAST(COUNT(CASE WHEN status='Completed' THEN 1 END) AS FLOAT) / NULLIF(COUNT(*), 0) * 100 FROM maintenance_records{where_clause_maint}", "%"),
            ('Active Driver Utilization', "SELECT CAST(COUNT(CASE WHEN status='On Trip' THEN 1 END) AS FLOAT) / NULLIF(COUNT(*), 0) * 100 FROM drivers", "%")
        ]

        for label, query, unit in metrics:
            val = self.db.execute_scalar(query)
            if val is None: val = 0
            
            card = QFrame()
            card.setObjectName('StatCard')
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(25, 20, 25, 20)
            
            lbl_name = QLabel(label)
            lbl_name.setStyleSheet('font-size: 11pt; color: #636E72;')
            
            lbl_val = QLabel(f"{val:,.1f} {unit}")
            lbl_val.setStyleSheet('font-size: 16pt; font-weight: bold; color: #0984E3;')
            lbl_val.setAlignment(Qt.AlignRight)
            
            card_layout.addWidget(lbl_name)
            card_layout.addStretch()
            card_layout.addWidget(lbl_val)
            self.metrics_container.addWidget(card)
