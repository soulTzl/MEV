"""Constant Product Market Maker Implementation"""

class CPMM:
    """
    Constant Product Market Maker: x * y = k
    """

    def __init__(self, reserve_x, reserve_y, fee=0.003):
        self.reserve_x = reserve_x
        self.reserve_y = reserve_y
        self.fee = fee
        self.k = reserve_x * reserve_y

    def get_amount_out(self, amount_in, reserve_in, reserve_out):
        """Calculate output amount"""
        if amount_in <= 0:
            return 0

        amount_in_with_fee = amount_in * (1 - self.fee)
        numerator = amount_in_with_fee * reserve_out
        denominator = reserve_in + amount_in_with_fee

        return numerator / denominator

    def get_spot_price(self):
        """Get current spot price"""
        return self.reserve_y / self.reserve_x

    def swap(self, amount_in, direction):
        """Execute swap"""
        if direction == 'x_to_y':
            amount_out = self.get_amount_out(amount_in, self.reserve_x, self.reserve_y)
            self.reserve_x += amount_in
            self.reserve_y -= amount_out
        else:
            amount_out = self.get_amount_out(amount_in, self.reserve_y, self.reserve_x)
            self.reserve_y += amount_in
            self.reserve_x -= amount_out

        return amount_out

    def copy(self):
        """Create a copy"""
        return CPMM(self.reserve_x, self.reserve_y, self.fee)

    def reset(self):
        """Reset to initial state"""
        # Store initial values in init
        pass
