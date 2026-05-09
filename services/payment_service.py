from models.payment_model import PaymentModel

class PaymentService:
    def __init__(self):
        self.model = PaymentModel()

    def automate_fee_generation(self, passenger_id, assignment_id, monthly_amount, month_year, due_date):
        """Automatically generates a monthly fee for a passenger assigned to a service."""
        return self.model.generate_fee(passenger_id, assignment_id, monthly_amount, month_year, due_date)

    def process_payment(self, passenger_id, amount, description, fee_id=None):
        """Records a payment and updates the due balance automatically."""
        if amount <= 0:
            raise ValueError("Payment amount must be greater than zero.")
        return self.model.record_payment(passenger_id, amount, description, fee_id)

    def get_passenger_billing_status(self, passenger_id):
        """Returns the current billing status for a passenger."""
        payments = self.model.get_passenger_payments(passenger_id)
        outstanding = self.model.get_outstanding_fees(passenger_id)
        return {
            'payments': payments,
            'outstanding_fees': outstanding
        }
