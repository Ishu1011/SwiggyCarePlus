import ssl
from src.common.config import settings

def kafka_options():
    result = {
        "bootstrap_servers": settings.KAFKA_BROKER,
        "security_protocol": settings.KAFKA_SECURITY_PROTOCOL,
    }
    if settings.KAFKA_SECURITY_PROTOCOL in {"SSL", "SASL_SSL"}:
        context = ssl.create_default_context(cafile=settings.KAFKA_CA_FILE or None)
        if settings.KAFKA_CERT_FILE and settings.KAFKA_KEY_FILE:
            context.load_cert_chain(settings.KAFKA_CERT_FILE, settings.KAFKA_KEY_FILE)
        result["ssl_context"] = context
    if settings.KAFKA_SECURITY_PROTOCOL.startswith("SASL"):
        result.update(sasl_mechanism=settings.KAFKA_SASL_MECHANISM,
                      sasl_plain_username=settings.KAFKA_USERNAME,
                      sasl_plain_password=settings.KAFKA_PASSWORD)
    return result
