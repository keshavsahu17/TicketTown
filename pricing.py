from datetime import date


class DynamicPricing:

    def calculate(self, base_price, show_date,
                  seat_type="Regular", is_holiday=False):

        price = base_price
        day = date.fromisoformat(show_date)

        if seat_type == "Premium":
            price += 5000

        if is_holiday:
            price = price * 130 // 100
        elif day.weekday() >= 5:
            price = price * 120 // 100

        return price
