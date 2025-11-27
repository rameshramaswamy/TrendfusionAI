# OpenTelemetry Configuration
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from src.core.config import settings
from src.db.session import engine

def setup_telemetry(app):
    """
    Initializes OpenTelemetry for the application.
    """
    # Define Resource (Service Name)
    resource = Resource.create({
        "service.name": settings.PROJECT_NAME,
        "service.version": settings.VERSION,
        "deployment.environment": "production" 
    })

    # Set up Tracer Provider
    provider = TracerProvider(resource=resource)
    
    # 1. Exporter: For Demo, we print to Console. 
    # In Prod, use OTLPSpanExporter to send to Datadog/Jaeger.
    processor = BatchSpanProcessor(ConsoleSpanExporter())
    provider.add_span_processor(processor)
    
    trace.set_tracer_provider(provider)

    # 2. Instrument FastAPI
    # This automatically traces every HTTP request
    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider)

    # 3. Instrument SQLAlchemy
    # This traces every SQL query
    SQLAlchemyInstrumentor().instrument(
        engine=engine.sync_engine, # OTEL often needs sync engine access for hooks
        tracer_provider=provider
    )