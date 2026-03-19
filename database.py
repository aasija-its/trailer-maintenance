import ssl
from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
import config


def get_session():
    auth = PlainTextAuthProvider(username=config.CASSANDRA_USERNAME, password=config.CASSANDRA_PASSWORD)

    if config.SSL_ENABLED:
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ssl_context.check_hostname = True
        ssl_context.verify_mode = ssl.CERT_REQUIRED
        ssl_context.load_default_certs()
        cluster = Cluster(
            config.CASSANDRA_HOSTS,
            port=config.CASSANDRA_PORT,
            auth_provider=auth,
            ssl_context=ssl_context,
        )
    else:
        cluster = Cluster(config.CASSANDRA_HOSTS, port=config.CASSANDRA_PORT, auth_provider=auth)

    session = cluster.connect()
    return session


def setup_keyspace_and_table(session):
    session.set_keyspace(config.KEYSPACE)


def insert_repair(session, record):
    session.set_keyspace(config.KEYSPACE)
    session.execute("""
        INSERT INTO repairs (
            record_id, trailer_number, trailer_location, destination,
            shipment_number, carrier, current_location, driver_name,
            driver_phone, repair_description, parts_used, mechanic,
            cost, status, notes, repair_date
        ) VALUES (
            %(record_id)s, %(trailer_number)s, %(trailer_location)s, %(destination)s,
            %(shipment_number)s, %(carrier)s, %(current_location)s, %(driver_name)s,
            %(driver_phone)s, %(repair_description)s, %(parts_used)s, %(mechanic)s,
            %(cost)s, %(status)s, %(notes)s, %(repair_date)s
        )
    """, record)


def fetch_all_repairs(session):
    session.set_keyspace(config.KEYSPACE)
    rows = session.execute("SELECT * FROM repairs")
    return list(rows)


def fetch_repair_by_trailer(session, trailer_number):
    session.set_keyspace(config.KEYSPACE)
    rows = session.execute(
        "SELECT * FROM repairs WHERE trailer_number = %s ALLOW FILTERING",
        (trailer_number,)
    )
    return list(rows)
