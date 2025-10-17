from datetime import datetime, timedelta
import os
import glob
import gzip
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

# Đọc ENV đã truyền từ docker-compose
AZURE_CONN_STR = os.environ.get("AZURE_BLOB_CONN_STR")
AZURE_CONTAINER = os.environ.get("AZURE_BLOB_CONTAINER", "pg-backup")
BACKUP_DIR = "/opt/airflow/backups"
RETENTION_DAYS = int(os.environ.get("BACKUP_RETENTION_DAYS", "7"))

default_args = {
    "owner": "dataeng",
    "retries": 1,
    "retry_delay": timedelta(minutes=5)
}

def upload_to_blob(**context):
    from azure.storage.blob import BlobServiceClient
    ti = context['ti']
    backup_path = ti.xcom_pull(task_ids="pg_dump_task")
    if not backup_path:
        raise ValueError("No backup file path from XCom!")

    blob_service = BlobServiceClient.from_connection_string(AZURE_CONN_STR)
    container_client = blob_service.get_container_client(AZURE_CONTAINER)

    blob_name = os.path.basename(backup_path)
    with open(backup_path, "rb") as data:
        container_client.upload_blob(name=blob_name, data=data, overwrite=True)

    print(f"[upload] Uploaded {blob_name} to container {AZURE_CONTAINER}")

def cleanup_local_old(**context):
    import time
    now = time.time()
    threshold = now - (RETENTION_DAYS * 24 * 3600)
    deleted = [] 
    for f in glob.glob(os.path.join(BACKUP_DIR, "*.sql.gz")):
        if os.path.getmtime(f) < threshold:
            os.remove(f)
            deleted.append(os.path.basename(f))
    print(f"[cleanup] Deleted local files (> {RETENTION_DAYS} days): {deleted}")

# Nếu không dùng lifecycle trên Azure, có thể xoá blob cũ ở đây
def cleanup_azure_old(**context):
    from azure.storage.blob import BlobServiceClient
    from datetime import timezone
    blob_service = BlobServiceClient.from_connection_string(AZURE_CONN_STR)
    container_client = blob_service.get_container_client(AZURE_CONTAINER)
    deleted = []
    for blob in container_client.list_blobs():
        # last_modified là datetime timezone-aware
        age_days = (datetime.now(timezone.utc) - blob.last_modified).days
        if age_days > RETENTION_DAYS:
            container_client.delete_blob(blob.name)
            deleted.append(blob.name)
    print(f"[cleanup] Deleted azure blobs (> {RETENTION_DAYS} days): {deleted}")

with DAG(
    dag_id="backup_postgres_to_azure",
    schedule_interval="0 2 * * *",  # chạy 02:00 mỗi ngày
    start_date=datetime(2025, 10, 1),
    catchup=False,
    default_args=default_args,
    tags=["backup", "postgres", "azure"],
) as dag:

    pg_dump_task = BashOperator(
        task_id="pg_dump_task",
        bash_command="bash -c '/opt/airflow/scripts/pg_backup.sh'",
        do_xcom_push=True,  # để lấy đường dẫn file trả về
        env={
            # truyền biến cho script (ưu tiên POSTGRES_* nếu set)
            "POSTGRES_HOST": os.environ.get("POSTGRES_HOST") or os.environ.get("PGHOST"),
            "POSTGRES_PORT": os.environ.get("POSTGRES_PORT") or os.environ.get("PGPORT"),
            "POSTGRES_DB": os.environ.get("POSTGRES_DB") or os.environ.get("PGDATABASE"),
            "POSTGRES_USER": os.environ.get("POSTGRES_USER") or os.environ.get("PGUSER"),
            "POSTGRES_PASSWORD": os.environ.get("POSTGRES_PASSWORD") or os.environ.get("PGPASSWORD"),
        }
    )

    upload_task = PythonOperator(
        task_id="upload_to_azure",
        python_callable=upload_to_blob,
        provide_context=True,
    )

    cleanup_local_task = PythonOperator(
        task_id="cleanup_local_old",
        python_callable=cleanup_local_old,
        provide_context=True,
    )

    # Nếu bạn dùng Lifecycle trên Azure, có thể bỏ task này
    cleanup_azure_task = PythonOperator(
        task_id="cleanup_azure_old",
        python_callable=cleanup_azure_old,
        provide_context=True,
    )

    pg_dump_task >> upload_task >> cleanup_local_task >> cleanup_azure_task
