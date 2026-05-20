from models.payment_model import get_all_payments, get_payments_for_passenger


def list_payments():
    return get_all_payments()


def payments_for_passenger(passenger_name):
    return get_payments_for_passenger(passenger_name)
