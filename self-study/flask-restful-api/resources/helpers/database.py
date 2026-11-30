import sqlalchemy as db


class Database:
    # The address names the psycopg2 driver only: the host, the user, the password and the database come
    # from the PG variables of libpq (PGHOST, PGUSER, PGPASSWORD and PGDATABASE)
    engine = db.create_engine(
        "postgresql+psycopg2://",
        connect_args={"client_encoding": "utf8"},
    )

    def __init__(self):
        try:
            self.connection = self.engine.connect()
            print("Database Instance Created")
        except Exception:
            print("Error on try create Database Instance")

    def executeQuery(self, query, parameters=None):
        try:
            # The values of parameters fill the :name placeholders of the query
            fetchQuery = self.connection.execute(db.text(query), parameters or {})
            self.connection.commit()  # Keeps what the query wrote
            print("Query successfully executed.")
            return fetchQuery
        except Exception:
            self.connection.rollback()  # Ends the failed transaction, so that the next query can run
            print("Error in: executeQuery")
