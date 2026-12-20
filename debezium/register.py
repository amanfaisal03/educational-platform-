import json
from getpass import getpass
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

connector = json.loads(Path(__file__).with_name("postgres-connector.json").read_text())
config = connector["config"]
config["database.password"] = getpass("PostgreSQL password for debezium: ")
url = f"http://127.0.0.1:8083/connectors/{connector['name']}"
request = Request(
    url + "/config",
    data=json.dumps(config).encode(),
    headers={"Content-Type": "application/json"},
    method="PUT",
)
try:
    with urlopen(request, timeout=60) as response:
        print(f"Connector registered. Check {url}/status")
except HTTPError as error:
    raise SystemExit(error.read().decode())
