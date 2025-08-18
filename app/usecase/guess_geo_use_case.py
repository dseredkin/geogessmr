from datetime import datetime

from interface.balance_repository_interface import BalanceRepositoryInterface
from interface.condition_repository_interface import ConditionRepositoryInterface
from interface.geo_recognition_interface import GeoRecognitionInterface as GeoRecognitionModel
from interface.ml_task_repository_interface import MLTaskRepositoryInterface
from interface.task_queue_publisher_interface import TaskQueuePublisherInterface
from interface.transaction_repository_interface import TransactionRepositoryInterface
from model.balance import Balance
from model.location import Location
from model.image import Image
from model.ml_task import MLTask, TaskStatus
from model.prediction import Prediction
from model.transaction import Transaction
from service.choice_provider import ChoiceProvider


class GuessGeoUseCase:
    def __init__(self,
                 balance_repository: BalanceRepositoryInterface,
                 condition_repository: ConditionRepositoryInterface,
                 ml_task_repository: MLTaskRepositoryInterface,
                 transaction_repository: TransactionRepositoryInterface,
                 task_queue_publisher: TaskQueuePublisherInterface,
                 choice_provider: ChoiceProvider,
                 model: GeoRecognitionModel = None):
        self._balance_repository = balance_repository
        self._condition_repository = condition_repository
        self._ml_task_repository = ml_task_repository
        self._transaction_repository = transaction_repository
        self._task_queue_publisher = task_queue_publisher
        self._choice_provider = choice_provider
        self._model = model

    def execute(self, user_id: int, image: Image, choices: list[str] = None):
        if choices is None:
            choices = self._choice_provider.get_choices() or [
                "San Jose", "San Diego", "Los Angeles", "Las Vegas", "San Francisco", "London"
            ]
        condition = self._condition_repository.get_by_user_id(user_id)
        if not condition:
            raise ValueError("User conditions not found")

        balance = self._balance_repository.get_by_owner_id(user_id)
        if not balance:
            raise ValueError("User balance not found")

        if balance.amount < condition.cost_per_request:
            raise ValueError("Insufficient funds to execute request")

        ml_task = MLTask(
            user_id=user_id,
            image_id=image.id,
            model_name="geo_recognition",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        task_id = self._ml_task_repository.add_task(ml_task)

        try:
            new_amount = balance.amount - condition.cost_per_request
            self._balance_repository.update_amount(balance.id, new_amount)

            self._transaction_repository.add_transaction(Transaction(
                amount=-condition.cost_per_request,
                balance_id=balance.id,
                task_id=task_id,
                timestamp=datetime.now(),
            ))

            if self._model:
                prediction = self._model.predict(image, choices)
                self._ml_task_repository.update_status(task_id, TaskStatus.SUCCEEDED, prediction)
                return Location(name=prediction.location_name)
            else:
                self._ml_task_repository.update_status(task_id, TaskStatus.RUNNING)
                self._task_queue_publisher.publish_task(task_id, image.id, choices)
                return task_id
        except Exception as e:
            self._ml_task_repository.update_status(task_id, TaskStatus.FAILED)
            try:
                tx = self._transaction_repository.get_by_task_id(task_id)
                if tx and tx.amount < 0:
                    current_balance = self._balance_repository.get_by_id(tx.balance_id)
                    if current_balance:
                        refund_amount = -tx.amount
                        self._balance_repository.update_amount(current_balance.id, current_balance.amount + refund_amount)
                        self._transaction_repository.add_transaction(Transaction(
                            amount=refund_amount,
                            balance_id=current_balance.id,
                            task_id=None,
                            timestamp=datetime.now(),
                        ))
            except Exception:
                pass
            raise e
