"""Login, registration and scheduling of the clinic, from one new database, through the web service.

A client registers and is logged in; the employee logs in and sees their consultations; an appointment for
the animal of the new client goes into the database, as the clinic would schedule it, and shows up on the
employee's list; the employee opens a report and logs out. Each check prints the sentence it demonstrates.

    python3 tests/end_to_end.py                  # against http://web
    python3 tests/end_to_end.py --base URL       # against another server, e.g. http://127.0.0.1:8080
"""

import http.cookiejar
import sys
import urllib.request

from check_pages import EMPLOYEE, FOLDER, NoRedirect, Snapshot, load_database, query, registration, request

SCHEDULE = (
    "INSERT INTO animal (animal_name, animal_species, animal_breed, fk_owner_cpf)"
    " VALUES ('Novelo', 'gato', 'siamês', '52998224725');"
    " INSERT INTO appointment (appointment_date, appointment_duration, appointment_type, appointment_status,"
    " fk_animal_id, fk_user_cpf, fk_employee_cpf, consultation_description)"
    " VALUES ('2019-07-01 09:30:00', 30, 'Consulta', 'Em Aberto', LAST_INSERT_ID(), '52998224725', '1',"
    " 'Tosse de bola de pelo')"
)


class Browser:
    """One session: a cookie jar, and redirects returned instead of followed."""

    def __init__(self, base):
        self.base = base
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), NoRedirect)

    def open(self, page, fields=None):
        status, location, body = request(self.opener, self.base, "POST" if fields is not None else "GET", page, fields)
        snapshot = Snapshot()
        snapshot.feed(body)
        text = [line.removeprefix("text: ") for line in snapshot.lines if line.startswith("text: ")]
        return status, (location or "").removeprefix(self.base), text


def check(sentence, condition, shown):
    if not condition:
        print(f"FAIL    {sentence}\n        got: {shown}")
        raise SystemExit(1)
    print(f"ok      {sentence}")


def main(argv):
    base = (argv[argv.index("--base") + 1] if "--base" in argv else "http://web").rstrip("/") + "/" + FOLDER
    load_database()

    client = Browser(base)
    status, location, _ = client.open("register.php", registration("Gertrudes Ronrom", "52998224725", "gertrudes", "novelos", "novelos"))
    check("A client who registers goes to the home page.", (status, location) == (302, "index.php"), (status, location))
    rows = query("SELECT user_name, user_type, LEFT(user_password, 4) FROM user WHERE user_cpf = '52998224725'")
    check("The new client is stored as Cliente, with a password_hash hash.", rows == ["row: Gertrudes Ronrom\tCliente\t$2y$"], rows)
    status, location, _ = client.open("logout.php")
    check("The session of the new client is open, and logout.php sends a client to schedule.php.", location == "schedule.php", location)

    employee = Browser(base)
    status, location, _ = employee.open("login.php", {**EMPLOYEE, "input-password": "not-this-one"})
    check("A wrong password keeps the employee out.", (status, location) == (200, ""), (status, location))
    status, location, _ = employee.open("login.php", EMPLOYEE)
    check("The employee logs in and goes to the appointments.", (status, location) == (302, "appointments.php"), (status, location))
    _, _, text = employee.open("appointments.php")
    check("The employee has two open consultations and one closed.", "Consultas em aberto: 2" in text and "Consultas fechadas: 1" in text, text)

    query(SCHEDULE)
    _, _, text = employee.open("appointments.php")
    check("An appointment scheduled for the new client counts as a third open consultation.", "Consultas em aberto: 3" in text, text)
    first = text.index("Espécie") + 1
    check(
        "It is the first line of the list, the latest by date, with the owner and the animal.",
        text[first : first + 6] == ["7", "2019-07-01 09:30:00", "Em Aberto", "Gertrudes Ronrom", "Novelo", "gato"],
        text[first : first + 6],
    )

    status, location, _ = employee.open("appointments.php", {"btn-report": "4"})
    _, _, text = employee.open("report.php")
    check("Picking appointment 4 opens its report.", location == "report.php" and "Somente um teste de uma descricao sobre um possivel relatorio" in text, text)

    employee.open("logout.php?logout")
    status, location, _ = employee.open("appointments.php")
    check("After logout.php?logout, the appointments page sends the employee to the login.", (status, location) == (302, "login.php"), (status, location))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
