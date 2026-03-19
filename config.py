import os

CASSANDRA_HOSTS = [os.environ.get("CASSANDRA_HOST", "trailer-maintenance-db.cassandra.cosmos.azure.com")]
CASSANDRA_PORT = int(os.environ.get("CASSANDRA_PORT", 10350))
CASSANDRA_USERNAME = os.environ.get("CASSANDRA_USERNAME", "trailer-maintenance-db")
CASSANDRA_PASSWORD = os.environ.get("CASSANDRA_PASSWORD", "")
KEYSPACE = "trailer_maintenance"
SSL_ENABLED = os.environ.get("SSL_ENABLED", "true").lower() == "true"
