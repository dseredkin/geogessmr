from dataclasses import dataclass
from decimal import Decimal


# Условия работы на платформе для пользователей
@dataclass(frozen=True)
class Condition:
    user_id: int
    # цена в валюте баланса, можно было бы выделить еще Currency/Money,
    # но пускай валюта будет виртуальная и одна
    cost_per_request: Decimal
    max_request_count_per_month: int
