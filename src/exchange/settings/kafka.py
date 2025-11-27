from pydantic_settings import BaseSettings, SettingsConfigDict


class KafkaSettings(BaseSettings):
    """Kafka config settings."""

    bootstrap_servers: str = "127.0.0.1:29092"
    orders_create_topic: str = "exchange-orders-create"
    orders_remove_topic: str = "exchange-orders-remove"
    orders_responce_topic: str = "exchange-orders-response"
    trades_topic: str = "exchange-trades"

    model_config = SettingsConfigDict(env_prefix="kafka_")


kafka_settings = KafkaSettings()
