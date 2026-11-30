"""Runs the person helper of the API against the sample data that tests/load_sql.py loads before it.

It lists the people, adds two made-up people, one of them with an apostrophe in the name, and lists them
again. Each list shows its keys, its number of people and the fields of the first and the last one, apart
from the e-mail addresses. At the end, another connection counts the people that the helper left in the
database, and the model of a person is given one of them.
"""

import sys

import psycopg2

sys.path.insert(0, ".")

from resources.helpers.person_helper import HelperPerson  # noqa: E402 - the folder of the API is put on the path first
from resources.models.person import Person  # noqa: E402

NEW_PEOPLE = [
    {
        "name": "Zeca Marreco",
        "title": "Mr.",
        "email": "zeca.marreco@example.org",
        "birthday": "1985-12-24",
    },
    {
        "name": "Joana D'Arc Pinguim",
        "title": "Ms.",
        "email": "joana.pinguim@example.org",
        "birthday": "1990-01-31",
    },
]


def show(label: str, people: object) -> None:
    """Prints the keys, the number of people and the first and the last person of a list."""
    if not isinstance(people, dict):
        print(f"{label}: {people!r}")
        return
    keys = [key for key in people if key not in ("email", b"email")]
    count = len(next(iter(people.values()), []))
    print(f"{label}: {count} people, keys {keys}")
    for position in (0, count - 1):
        if count:
            print("    ", {key: people[key][position] for key in keys})


helper = HelperPerson()
show("getAllPersons", helper.getAllPersons())
for person in NEW_PEOPLE:
    print(f"createPerson({person['name']}): {helper.createPerson(dict(person))}")
show("getAllPersons", helper.getAllPersons())

# What the helper left in the database, seen from a connection of its own.
with psycopg2.connect("") as other, other.cursor() as cursor:
    cursor.execute('SELECT count(*) FROM "Person"')
    print(f"people seen from another connection: {cursor.fetchone()[0]}")

# The model of a person, whose createPerson does not validate nor insert anything yet.
try:
    print(f"Person().createPerson: {Person().createPerson(dict(NEW_PEOPLE[0]))}")
except TypeError as error:
    print(f"Person().createPerson: TypeError: {error}")
