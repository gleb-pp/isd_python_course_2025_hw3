from pydantic_settings import BaseSettings, SettingsConfigDict


class KafkaSettings(BaseSettings):
    """Kafka config settings."""

    bootstrap_servers: str = "localhost:9092"
    orders_create_topic: str = "exchange-orders-create"
    orders_remove_topic: str = "exchange-orders-remove"
    orders_responce_topic: str = "exchange-orders-responce"
    trades_topic: str = "exchange-trades"

    model_config = SettingsConfigDict(env_prefix="kafka_")


kafka_settings = KafkaSettings()
