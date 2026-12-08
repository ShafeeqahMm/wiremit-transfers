from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")      # 3%
MINIMUM_FEE = Decimal("2.00")


def calculate_fee(amount):
    fee = Decimal(str(amount)) * FEE_RATE
    if fee < MINIMUM_FEE:
        fee = MINIMUM_FEE
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)