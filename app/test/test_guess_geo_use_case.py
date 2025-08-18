from decimal import Decimal

import pytest
from model.location import Location
from model.ml_task import TaskStatus


class TestGuessGeoUseCase:

    def test_successful_geo_recognition_returns_location(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image
    ):
        user_id = 1

        result = guess_geo_use_case_with_mock.execute(user_id, test_image)

        assert isinstance(result, Location)

    def test_successful_geo_recognition_returns_correct_location_name(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image
    ):
        user_id = 1

        result = guess_geo_use_case_with_mock.execute(user_id, test_image)

        assert result.name == "Russia"

    def test_successful_geo_recognition_calls_model_with_correct_parameters(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            mock_geo_recognition_model
    ):
        user_id = 1

        guess_geo_use_case_with_mock.execute(user_id, test_image)

        mock_geo_recognition_model.predict.assert_called_once_with(
            test_image,
            ['San Jose', 'San Diego', 'Los Angeles', 'Las Vegas', 'San Francisco', 'London']
        )

    def test_user_condition_not_found_raises_error(self, guess_geo_use_case_with_mock, test_image):
        non_existent_user_id = 999

        with pytest.raises(ValueError, match="User conditions not found"):
            guess_geo_use_case_with_mock.execute(non_existent_user_id, test_image)

    def test_user_balance_not_found_raises_error(self, guess_geo_use_case_with_mock, test_user_condition, test_image):
        user_id = 1  # User has condition but no balance

        with pytest.raises(ValueError, match="User balance not found"):
            guess_geo_use_case_with_mock.execute(user_id, test_image)

    def test_insufficient_balance_raises_error(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_image,
            balance_repository,
            session
    ):
        user_id = 1
        low_balance_amount = Decimal("5.00")

        from adapter.model.balance_table import BalanceTable
        low_balance_table = BalanceTable(
            owner_id=user_id,
            amount=low_balance_amount
        )
        session.add(low_balance_table)
        session.commit()

        with pytest.raises(ValueError, match="Insufficient funds to execute request"):
            guess_geo_use_case_with_mock.execute(user_id, test_image)

    def test_model_prediction_failure_raises_error(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            mock_geo_recognition_model
    ):
        user_id = 1
        mock_geo_recognition_model.predict.side_effect = Exception("Model error")

        with pytest.raises(Exception, match="Model error"):
            guess_geo_use_case_with_mock.execute(user_id, test_image)


class TestGuessGeoUseCaseBalanceOperations:

    def test_balance_deduction_after_successful_prediction(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            balance_repository
    ):
        user_id = 1
        initial_balance_amount = test_user_balance.amount
        expected_cost = test_user_condition.cost_per_request

        guess_geo_use_case_with_mock.execute(user_id, test_image)

        updated_balance = balance_repository.get_by_owner_id(user_id)
        expected_balance_after_deduction = initial_balance_amount - expected_cost
        assert updated_balance.amount == expected_balance_after_deduction

    def test_balance_refund_on_prediction_failure(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            balance_repository,
            mock_geo_recognition_model
    ):
        user_id = 1
        initial_balance_amount = test_user_balance.amount
        mock_geo_recognition_model.predict.side_effect = Exception("Model error")

        with pytest.raises(Exception, match="Model error"):
            guess_geo_use_case_with_mock.execute(user_id, test_image)

        balance_after_error = balance_repository.get_by_owner_id(user_id)
        assert balance_after_error.amount == initial_balance_amount


class TestGuessGeoUseCaseTaskOperations:

    def test_ml_task_creation_count(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            ml_task_repository
    ):
        user_id = 1

        guess_geo_use_case_with_mock.execute(user_id, test_image)

        user_tasks = ml_task_repository.get_by_user_id(user_id)
        assert len(user_tasks) == 1

    def test_ml_task_status_updates_to_succeeded(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            ml_task_repository
    ):
        user_id = 1

        guess_geo_use_case_with_mock.execute(user_id, test_image)

        user_tasks = ml_task_repository.get_by_user_id(user_id)
        assert user_tasks[0].status == TaskStatus.SUCCEEDED

    def test_async_task_creation_returns_task_id(
            self,
            guess_geo_use_case_async,
            test_user_condition,
            test_user_balance,
            test_image
    ):
        user_id = 1

        result = guess_geo_use_case_async.execute(user_id, test_image)

        assert isinstance(result, int)

    def test_async_task_creation_returns_positive_task_id(
            self,
            guess_geo_use_case_async,
            test_user_condition,
            test_user_balance,
            test_image
    ):
        user_id = 1

        result = guess_geo_use_case_async.execute(user_id, test_image)

        assert result > 0

    def test_async_task_publishes_to_queue(
            self,
            guess_geo_use_case_async,
            test_user_condition,
            test_user_balance,
            test_image,
            mock_task_queue_publisher
    ):
        user_id = 1

        guess_geo_use_case_async.execute(user_id, test_image)

        mock_task_queue_publisher.publish_task.assert_called_once()


class TestGuessGeoUseCaseTransactionOperations:

    def test_transaction_creation_count_after_prediction(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            transaction_repository
    ):
        user_id = 1

        guess_geo_use_case_with_mock.execute(user_id, test_image)

        user_transactions = transaction_repository.get_by_balance_id(test_user_balance.id)
        assert len(user_transactions) == 1

    def test_transaction_amount_after_prediction(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            transaction_repository
    ):
        user_id = 1
        expected_debit_amount = -test_user_condition.cost_per_request

        guess_geo_use_case_with_mock.execute(user_id, test_image)

        user_transactions = transaction_repository.get_by_balance_id(test_user_balance.id)
        assert user_transactions[0].amount == expected_debit_amount

    def test_refund_transaction_count_on_failure(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            transaction_repository,
            mock_geo_recognition_model
    ):
        user_id = 1
        mock_geo_recognition_model.predict.side_effect = Exception("Model error")

        with pytest.raises(Exception, match="Model error"):
            guess_geo_use_case_with_mock.execute(user_id, test_image)

        user_transactions = transaction_repository.get_by_balance_id(test_user_balance.id)
        assert len(user_transactions) == 2

    def test_refund_transaction_debit_amount_on_failure(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            transaction_repository,
            mock_geo_recognition_model
    ):
        user_id = 1
        expected_cost = test_user_condition.cost_per_request
        mock_geo_recognition_model.predict.side_effect = Exception("Model error")

        with pytest.raises(Exception, match="Model error"):
            guess_geo_use_case_with_mock.execute(user_id, test_image)

        user_transactions = transaction_repository.get_by_balance_id(test_user_balance.id)
        debit_transaction = next(tx for tx in user_transactions if tx.amount < 0)
        assert debit_transaction.amount == -expected_cost

    def test_refund_transaction_credit_amount_on_failure(
            self,
            guess_geo_use_case_with_mock,
            test_user_condition,
            test_user_balance,
            test_image,
            transaction_repository,
            mock_geo_recognition_model
    ):
        user_id = 1
        expected_cost = test_user_condition.cost_per_request
        mock_geo_recognition_model.predict.side_effect = Exception("Model error")

        with pytest.raises(Exception, match="Model error"):
            guess_geo_use_case_with_mock.execute(user_id, test_image)

        user_transactions = transaction_repository.get_by_balance_id(test_user_balance.id)
        refund_transaction = next(tx for tx in user_transactions if tx.amount > 0)
        assert refund_transaction.amount == expected_cost
