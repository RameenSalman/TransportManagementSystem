from views.common import TablePage
from database.db_handler import DatabaseHandler

class PassengerDashboardPage(TablePage):
    def __init__(self, username):
        self.db = DatabaseHandler()
        columns = ['Booking ID', 'Route', 'Date', 'Status']
        
        # Fetch only bookings for this passenger
        query = """
            SELECT b.id, r.origin + ' to ' + r.destination, b.booking_date, b.status
            FROM bookings b
            JOIN assignments a ON b.assignment_id = a.id
            JOIN routes r ON a.route_id = r.id
            JOIN passengers p ON b.passenger_id = p.id
            JOIN users u ON p.user_id = u.id
            WHERE u.username = ?
        """
        rows = self.db.execute_query(query, (username,), fetch=True)
        super().__init__('Passenger Dashboard', 'Your confirmed bookings and trip history', columns, rows)
