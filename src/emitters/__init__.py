"""Emitter wrappers for REST and Kafka transports."""

from src.emitters.rest import create_rest_emitter
from src.emitters.kafka import create_kafka_emitter

__all__ = ["create_rest_emitter", "create_kafka_emitter"]
