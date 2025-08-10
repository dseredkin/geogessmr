import json
import time
from typing import List

import pika
from interface.task_queue_publisher_interface import TaskQueuePublisherInterface


class RabbitMQPublisher(TaskQueuePublisherInterface):
    def __init__(self, queue_name: str, rabbitmq_url: str):
        self.queue_name = queue_name
        self.rabbitmq_url = rabbitmq_url
        self.connection = None
        self.channel = None

    def _ensure_connection(self, retries: int = 5, delay_seconds: float = 1.0):
        if self.connection and self.channel and self.connection.is_open and self.channel.is_open:
            return

        last_exc = None
        for _ in range(retries):
            try:
                if self.connection and self.connection.is_open:
                    try:
                        self.connection.close()
                    except Exception:
                        pass
                self.connection = pika.BlockingConnection(pika.URLParameters(self.rabbitmq_url))
                self.channel = self.connection.channel()
                self.channel.queue_declare(queue=self.queue_name, durable=True)
                return
            except Exception as e:
                last_exc = e
                time.sleep(delay_seconds)
        if last_exc:
            raise last_exc

    def publish_task(self, task_id: int, image_id: str, choices: List[str]):
        body = json.dumps({
            "task_id": task_id,
            "image_id": image_id,
            "choices": choices
        })
        try:
            self._ensure_connection()
            self.channel.basic_publish(
                exchange='',
                routing_key=self.queue_name,
                body=body,
                properties=pika.BasicProperties(delivery_mode=2)
            )
            print(f"Task published for image {image_id}, task_id {task_id}")
        except Exception:
            # try one reconnect and resend
            self._ensure_connection()
            self.channel.basic_publish(
                exchange='',
                routing_key=self.queue_name,
                body=body,
                properties=pika.BasicProperties(delivery_mode=2)
            )
            print(f"Task published after reconnect for image {image_id}, task_id {task_id}")
