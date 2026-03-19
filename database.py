from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
import config


def get_session():
    cluster = Cluster(config.CASSANDRA_HOSTS, port=config.CASSANDRA_PORT)
    session = cluster.connect()
    return session


def setup_keyspace_and_table(session):
    session.execute(f"""
        CREATE KEYSPACE IF NOT EXISTS {config.KEYSPACE}
        WITH replication = {{'class': 'SimpleStrategy', 'replication_factor': '1'}}
    """)
    session.set_keyspace(config.KEYSPACE)

    session.execute("""
        CREATE TABLE IF NOT EXISTS repairs (
            record_id uuid PRIMARY KEY,
            trailer_number text,
            trailer_location text,
            destination text,
            shipment_number text,
            carrier text,
            current_location text,
            driver_name text,
            driver_phone text,
            repair_description text,
            parts_used text,
            mechanic text,
            cost double,
            status text,
            notes text,
            repair_date timestamp
        )
    """)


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
