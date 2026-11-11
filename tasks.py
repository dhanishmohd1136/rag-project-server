import os
import time
from dotenv import load_dotenv
from celery import Celery
from database import supabase

load_dotenv()

# Read broker and result backend URLs from environment variables
broker_url = os.getenv("CELERY_BROKER_URL") or os.getenv("REDIS_URL", "redis://localhost:6380/0")
result_backend = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6380/1")

# Create celery app
celery_app = Celery(
    'document_processor',
    broker=broker_url,
    backend=result_backend,
)

# Standard alias for Celery discovery
app = celery_app


@celery_app.task(name="tasks.process_document")
def process_document(document_id: str):
    """ Simple test task """

    # Step 1 : Update the status to processing

    supabase.table("project_documents").update({'processing_status': "processing"}).eq('id', document_id).execute()
    print(f'Processing document {document_id}')

    # Step 2 : Simulate actual work (partitioning ,chunking ,etc)

    time.sleep(5)

    # step 3 : update the status to "completed"
    supabase.table("project_documents").update({'processing_status': "completed"}).eq('id', document_id).execute()

    print(f'Celery task Processing document is completed {document_id}')

    return {
        "status": "success",
        "document_id": document_id
    }


# Backward compatibility task and alias for previous typo
@celery_app.task(name="tasks.process_documet")
def process_documet(document_id: str):
    return process_document(document_id)