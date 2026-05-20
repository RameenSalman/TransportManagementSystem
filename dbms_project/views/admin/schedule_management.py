from views.common import TablePage
from database.db_handler import DatabaseHandler
from PyQt5.QtWidgets import QMessageBox

class ScheduleManagementPage(TablePage):
    def __init__(self):
        self.db = DatabaseHandler()
        self._auto_complete_schedules()
        
        columns = ['ID', 'Assignment', 'Departure', 'Arrival', 'Status']
        rows = self.fetch_schedules()
        super().__init__('Schedule Management', 'Monitor auto-generated transport schedules', columns, rows)

    def _auto_complete_schedules(self):
        """Automatically marks schedules as 'Completed' if arrival time has passed."""
        try:
            self.db.execute_query(
                "UPDATE schedules SET status = 'Completed' WHERE arrival_time < GETDATE() AND status = 'Scheduled'"
            )
        except Exception as e:
            print(f"Error auto-completing schedules: {e}")

    def fetch_schedules(self):
        query = """
            SELECT s.id, r.origin + ' to ' + r.destination, s.departure_time, s.arrival_time, s.status
            FROM schedules s
            JOIN assignments a ON s.assignment_id = a.id
            JOIN routes r ON a.route_id = r.id
            ORDER BY s.departure_time DESC
        """
        return self.db.execute_query(query, fetch=True)

    def refresh(self):
        self._auto_complete_schedules()
        self.update_table(self.fetch_schedules())
