from datetime import datetime

from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.condition_repository_interface import ConditionRepositoryInterface
from interface.geo_recognition_interface import GeoRecongitionInterface as GeoRecognitionModel
from interface.ml_task_repository_interface import MLTaskRepositoryInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from model.balance import Balance
from model.country import Country
from model.image import Image
from model.ml_task import MLTask, TaskStatus
from model.prediction import Prediction
from model.transaction import Transaction


class GuessGeoUseCase:
    def __init__(self,
                 model: GeoRecognitionModel,
                 balance_repository: BalanceRepositoryInterface,
                 ml_task_repository: MLTaskRepositoryInterface,
                 condition_repository: ConditionRepositoryInterface,
                 transaction_repository: TransactionRepositoryInterface):
        self._model = model
        self._balance_repository = balance_repository
        self._ml_task_repository = ml_task_repository
        self._condition_repository = condition_repository
        self._transaction_repository = transaction_repository

    def execute(self, user_id: int, image: Image) -> Country:
        condition = self._condition_repository.get_by_user_id(user_id)
        if not condition:
            raise ValueError("Условия пользователя не найдены")

        balance = self._balance_repository.get_by_owner_id(user_id)
        if not balance:
            raise ValueError("Баланс пользователя не найден")

        if balance.amount < condition.cost_per_request:
            raise ValueError("Недостаточно средств для выполнения запроса")

        ml_task = MLTask(
            user_id=user_id,
            image_id=image.id,
            model_name="geo_recognition",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )

        task_id = self._ml_task_repository.add_task(ml_task)

        try:
            self._ml_task_repository.update_status(task_id, TaskStatus.RUNNING)

            prediction = self._model.predict(image=image)

            self._ml_task_repository.update_status(task_id, TaskStatus.SUCCEEDED, prediction)

            new_balance_amount = balance.amount - condition.cost_per_request
            self._balance_repository.update_amount(balance.id, new_balance_amount)

            transaction = Transaction(
                amount=-condition.cost_per_request,
                balance_id=balance.id,
                task_id=task_id,
                timestamp=datetime.now()
            )
            self._transaction_repository.add_transaction(transaction)

            return Country(prediction.country_name)

        except Exception as e:
            self._ml_task_repository.update_status(task_id, TaskStatus.FAILED)
            raise e
