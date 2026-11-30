import os

# The address names the psycopg2 driver only: the host, the user, the password and the database come from
# the PG variables of libpq (PGHOST, PGUSER, PGPASSWORD and PGDATABASE)

basedir = os.path.abspath(
    os.path.dirname(__file__)
)  # Find the dir where this file is in (root dir of the api)
SQLALCHEMY_ECHO = False
SQLALCHEMY_TRACK_MODIFICATIONS = True
SQLALCHEMY_DATABASE_URI = "postgresql+psycopg2://"
