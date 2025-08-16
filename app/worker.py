import argparse
import logging
import os
import time

from adapter.repository.ml_task_repository import MLTaskRepository
from adapter.repository.balance_repository import BalanceRepository
from adapter.repository.transaction_repository import TransactionRepository
from di.dependencies import get_sessionmaker
from infrastructure.messaging.rabbitmq_worker import RabbitMQWorker

logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(name)s — %(levelname)s — %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='ML Worker')
    parser.add_argument('--worker-id', default='worker-1', help='Worker ID')
    args = parser.parse_args()

    worker_id = args.worker_id

    rabbitmq_host = os.getenv('RABBITMQ_HOST', 'rabbitmq')
    rabbitmq_port = os.getenv('RABBITMQ_PORT', '5672')
    rabbitmq_username = os.getenv('RABBITMQ_USERNAME', 'guest')
    rabbitmq_password = os.getenv('RABBITMQ_PASSWORD', 'guest')
    images_storage_path = os.getenv('IMAGES_STORAGE_PATH', '/app/storage/images')

    rabbitmq_url = f"amqp://{rabbitmq_username}:{rabbitmq_password}@{rabbitmq_host}:{rabbitmq_port}/"

    logger.info(f"Starting ML worker {worker_id}")
    logger.info(f"Connecting to RabbitMQ at {rabbitmq_url}")

    time.sleep(10)

    try:
        session_factory = get_sessionmaker()
        ml_task_repository = MLTaskRepository(session_factory)
        balance_repository = BalanceRepository(session_factory)
        transaction_repository = TransactionRepository(session_factory)
        worker = RabbitMQWorker(
            queue_name="ml_tasks",
            rabbitmq_url=rabbitmq_url,
            ml_task_repository=ml_task_repository,
            balance_repository=balance_repository,
            transaction_repository=transaction_repository,
            storage_path=images_storage_path
        )
        logger.info(f"Worker {worker_id} started, waiting for messages...")
        worker.start()
    except Exception as e:
        logger.exception(f"Failed to start worker {worker_id}")
        raise


if __name__ == "__main__":
    main()
