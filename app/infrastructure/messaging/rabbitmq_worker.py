import json
import logging
from datetime import datetime

import pika
from adapter.ml.street_clip_model_adapter import StreetClipAdapter
from model.image import Image
from model.ml_task import TaskStatus
from model.transaction import Transaction
from service.file_storage import FileStorage

logger = logging.getLogger(__name__)


class RabbitMQWorker:
    def __init__(self, queue_name: str, rabbitmq_url: str, ml_task_repository,
                 balance_repository, transaction_repository, storage_path: str = "/app/storage/images"):
        self.queue_name = queue_name
        self.rabbitmq_url = rabbitmq_url
        self.connection = pika.BlockingConnection(pika.URLParameters(rabbitmq_url))
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue=queue_name, durable=True)
        self.adapter = StreetClipAdapter()
        self.file_storage = FileStorage(storage_path)
        self.ml_task_repository = ml_task_repository
        self.balance_repository = balance_repository
        self.transaction_repository = transaction_repository

    def start(self):
        def callback(ch, method, properties, body):
            task_id = None
            try:
                logger.info(f"Received message: {body.decode()}")
                data = json.loads(body)
                task_id = data.get("task_id")
                image_id = data.get("image_id")
                choices = data.get("choices")

                logger.info(f"Processing task {task_id} for image {image_id} with choices: {choices}")

                if not task_id or not image_id or not choices:
                    raise ValueError("Invalid task: missing task_id, image_id or choices")

                logger.info(f"Loading image {image_id} from storage...")
                image_bytes = self.file_storage.get_image(image_id)
                logger.info(f"Image loaded, size: {len(image_bytes)} bytes")

                image = Image(id=image_id, data=image_bytes)
                logger.info("Starting ML prediction...")
                prediction = self.adapter.predict(image, choices)

                logger.info(f"Prediction completed: {prediction.location_name} for image {image_id}, task {task_id}")
                logger.info("Updating task status to SUCCEEDED...")
                self.ml_task_repository.update_status(task_id, TaskStatus.SUCCEEDED, prediction)
                logger.info("Task completed successfully")
                ch.basic_ack(delivery_tag=method.delivery_tag)
            except FileNotFoundError:
                logger.error("Image file not found")
                if task_id:
                    self.ml_task_repository.update_status(task_id, TaskStatus.FAILED)
                    try:
                        tx = self.transaction_repository.get_by_task_id(task_id)
                        if tx and tx.amount < 0:
                            txs = self.transaction_repository.get_by_balance_id(tx.balance_id)
                            if not any(t.amount == -tx.amount for t in txs):
                                balance = self.balance_repository.get_by_id(tx.balance_id)
                                if balance:
                                    refund_amount = -tx.amount
                                    self.balance_repository.update_amount(balance.id, balance.amount + refund_amount)
                                    self.transaction_repository.add_transaction(
                                        Transaction(
                                            amount=refund_amount,
                                            balance_id=balance.id,
                                            task_id=None,
                                            timestamp=datetime.now(),
                                        )
                                    )
                    except Exception:
                        pass
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            except Exception as e:
                logger.exception(f"Error processing message: {e}")
                if task_id:
                    self.ml_task_repository.update_status(task_id, TaskStatus.FAILED)
                    try:
                        tx = self.transaction_repository.get_by_task_id(task_id)
                        if tx and tx.amount < 0:
                            txs = self.transaction_repository.get_by_balance_id(tx.balance_id)
                            if not any(t.amount == -tx.amount for t in txs):
                                balance = self.balance_repository.get_by_id(tx.balance_id)
                                if balance:
                                    refund_amount = -tx.amount
                                    self.balance_repository.update_amount(balance.id, balance.amount + refund_amount)
                                    self.transaction_repository.add_transaction(
                                        Transaction(
                                            amount=refund_amount,
                                            balance_id=balance.id,
                                            task_id=None,
                                            timestamp=datetime.now(),
                                        )
                                    )
                    except Exception:
                        pass
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(queue=self.queue_name, on_message_callback=callback)
        logger.info(f"Worker started, waiting for messages in queue '{self.queue_name}'...")
        self.channel.start_consuming()
