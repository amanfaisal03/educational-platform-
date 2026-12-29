import sys
from getpass import getpass
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Config import settings

config = {

    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "postgres",
    "database.port": "5432",
    "database.user": "debezium",
    "database.password": getpass("Database password: "),
    "database.dbname": "platformdb",


    "topic.prefix": "educational",
    "table.include.list": (
        "public.grades,public.courses,public.units,"
        "public.lessons,public.users,public.materials,public.user_courses,public.debezium_signal"
    ),
    "column.include.list": (
        r"public\.(grades|courses|units|lessons|debezium_signal)\..*,"
        r"public\.users\.(id|name|is_deleted),"
        r"public\.materials\.(id|type|lesson_id),"
        r"public\.user_courses\.(id|user_id|course_id|status|expires_at)"
    ),

    "plugin.name": "pgoutput",
    "slot.name": "educational_slot",
    "publication.name": "educational_publication",
    "publication.autocreate.mode": "disabled",

    "key.converter": "org.apache.kafka.connect.json.JsonConverter",
    "key.converter.schemas.enable": "false",
    "value.converter": "org.apache.kafka.connect.json.JsonConverter",
    "value.converter.schemas.enable": "false",

    "snapshot.mode": "initial",
    "signal.data.collection": "public.debezium_signal",
    "incremental.snapshot.chunk.size": "1000",
}

response = requests.put(
    f"{settings.CONNECT_URL}/connectors/{settings.CONNECTOR_NAME}/config",
    json=config,
    timeout=60,
)

response.raise_for_status()
