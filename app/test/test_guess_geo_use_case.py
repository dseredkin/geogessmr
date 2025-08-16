from decimal import Decimal
from unittest.mock import Mock

import pytest
from model.balance import Balance
from model.condition import Condition
from model.country import Country
from model.image import Image
from model.ml_task import MLTask, TaskStatus
from model.prediction import Prediction
from model.transaction import Transaction
from usecase.guess_geo_use_case import GuessGeoUseCase


class TestGuessGeoUseCase:

    @pytest.fixture
    def mock_model(self):
        model = Mock()
        prediction = Prediction(country_name="Russia")
        model.predict.return_value = prediction
        return model

    @pytest.fixture
    def guess_geo_use_case(self, mock_model, balance_repository, ml_task_repository,
                           condition_repository, transaction_repository):
        from unittest.mock import Mock
        from service.choice_provider import ChoiceProvider
        
        mock_publisher = Mock()
        choice_provider = ChoiceProvider()
        
        return GuessGeoUseCase(
            balance_repository=balance_repository,
            condition_repository=condition_repository,
            ml_task_repository=ml_task_repository,
            transaction_repository=transaction_repository,
            task_queue_publisher=mock_publisher,
            choice_provider=choice_provider,
            model=mock_model
        )

    @pytest.fixture
    def sample_image(self):
        return Image(id="1", data=b"fake_image_data")

    @pytest.fixture
    def sample_condition(self, session):
        from adapter.model.condition_table import ConditionTable
        condition_table = ConditionTable(
            user_id=1,
            cost_per_request=Decimal("10.00"),
            max_request_count_per_month=100
        )
        session.add(condition_table)
        session.commit()
        return condition_table

    @pytest.fixture
    def sample_balance(self, balance_repository):
        balance = Balance(
            owner_id=1,
            amount=Decimal("100.00")
        )
        balance_id = balance_repository.add_balance(balance)
        return balance_repository.get_by_id(balance_id)

    def test_successful_geo_recognition(self, guess_geo_use_case, sample_condition,
                                        sample_balance, sample_image, mock_model):
        user_id = 1

        result = guess_geo_use_case.execute(user_id, sample_image)

        assert isinstance(result, Country)
        assert result.name == "Russia"
        mock_model.predict.assert_called_once_with(sample_image, ['San Jose', 'San Diego', 'Los Angeles', 'Las Vegas', 'San Francisco', 'London'])

    def test_user_condition_not_found(self, guess_geo_use_case, sample_image):
        user_id = 999

        with pytest.raises(ValueError, match="User conditions not found"):
            guess_geo_use_case.execute(user_id, sample_image)

    def test_user_balance_not_found(self, guess_geo_use_case, sample_condition, sample_image):
        user_id = 1

        with pytest.raises(ValueError, match="User balance not found"):
            guess_geo_use_case.execute(user_id, sample_image)

    def test_insufficient_balance(self, guess_geo_use_case, sample_condition, sample_image, balance_repository,
                                  session):
        user_id = 1

        from adapter.model.balance_table import BalanceTable
        balance_table = BalanceTable(
            owner_id=user_id,
            amount=Decimal("5.00")
        )
        session.add(balance_table)
        session.commit()

        with pytest.raises(ValueError, match="Insufficient funds to execute request"):
            guess_geo_use_case.execute(user_id, sample_image)

    def test_model_prediction_failure(self, guess_geo_use_case, sample_condition,
                                      sample_balance, sample_image, mock_model):
        user_id = 1
        mock_model.predict.side_effect = Exception("Model error")

        with pytest.raises(Exception, match="Model error"):
            guess_geo_use_case.execute(user_id, sample_image)

    def test_balance_deduction_after_successful_prediction(self, guess_geo_use_case,
                                                           sample_condition, sample_balance,
                                                           sample_image, balance_repository):
        user_id = 1
        initial_balance = sample_balance.amount

        guess_geo_use_case.execute(user_id, sample_image)

        updated_balance = balance_repository.get_by_owner_id(user_id)
        expected_balance = initial_balance - sample_condition.cost_per_request
        assert updated_balance.amount == expected_balance

    def test_ml_task_status_updates(self, guess_geo_use_case, sample_condition,
                                    sample_balance, sample_image, ml_task_repository):
        user_id = 1

        guess_geo_use_case.execute(user_id, sample_image)

        tasks = ml_task_repository.get_by_user_id(user_id)
        assert len(tasks) == 1
        assert tasks[0].status == TaskStatus.SUCCEEDED

    def test_transaction_created_after_prediction(self, guess_geo_use_case, sample_condition,
                                                  sample_balance, sample_image, transaction_repository):
        user_id = 1

        guess_geo_use_case.execute(user_id, sample_image)

        transactions = transaction_repository.get_by_balance_id(sample_balance.id)
        assert len(transactions) == 1
        assert transactions[0].amount == -sample_condition.cost_per_request
