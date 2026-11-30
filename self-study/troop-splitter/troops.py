import sys

troops = []
commanders = []
smallest_c = 0  # smallest capacity
total_count = 0  # Total number of troops


class Troop:
    def __init__(self, kind, quantity, level, name):
        self.set_kind(kind)
        self.set_quantity(quantity)
        self.set_level(level)
        self.set_name(name)

    # Getters
    def get_kind(self):
        return self.kind

    def get_quantity(self):
        return self.quantity

    def get_level(self):
        return self.level

    def get_name(self):
        return self.name

    # Setters
    def set_quantity(self, value):
        self.quantity = value

    def set_kind(self, value):
        self.kind = value

    def set_level(self, value):
        self.level = value

    def set_total(self, value):
        self.total = value

    def set_name(self, value):
        self.name = value

    # Gets the troops saved in the file
    def get_from_file(self):
        with open("troops.in") as troop_file:
            total = 0
            lines = troop_file.readlines()  # Puts each line (\n) in a position of lines
            if lines == "":
                # Add the option to add or edit the number of troops
                print("Empty file.")
                sys.exit(0)
            else:
                troops.pop()
                n = len(lines)
                # Takes the troops of the line and puts them in the list of objects called troops
                for i in range(n):
                    aux_k, aux_n, aux_q, aux_l = lines[i].split("-")
                    aux_l = aux_l.replace("\n", "")
                    total += int(aux_q)
                    troops.append(Troop(aux_k, int(aux_q), int(aux_l), aux_n))
        return total


class Commander:
    def __init__(self, name, capacity, level):  # Constructor of a commander
        self.name = name
        self.capacity = capacity
        self.level = level
        self.troops = []

    # Getters (note: Python does not need getters)
    def get_name(self):
        return self.name

    def get_capacity(self):
        return self.capacity

    def get_level(self):
        return self.level

    # Setters
    def set_name(self, value):
        self.name = value

    def set_capacity(self, value):
        self.capacity = value

    def set_level(self, value):
        self.level = value


###################### MAIN ##################
troops.append(Troop("", 0, 0, ""))
total_count = troops[0].get_from_file()
n = len(troops)
for i in range(n):
    print(
        troops[i].get_kind(),
        "\n--->level:",
        troops[i].get_level(),
        " - Quantity:",
        troops[i].get_quantity(),
        sep="",
    )
print(total_count)

count = int(input("Number of commanders: "))  # Reads the number of commanders
# Reads the values of the commanders:
for i in range(count):
    aux_n = i  # input("Type the name of the commander: ")
    aux_c = 100000  # input("Type the capacity of the commander: ")
    aux_l = 100000  # input("Type the level of the commander: ")
    commanders.append(Commander(aux_n, aux_c, aux_l))

# Splitting
for i in range(n):  # Number of troops
    for j in range(count):  # Number of commanders
        if j == 0:
            commanders[j].troops.append(
                Troop(
                    troops[i].get_kind(),
                    (
                        troops[i].get_quantity() // count
                        + troops[i].get_quantity() % count
                    ),
                    troops[i].get_level(),
                    troops[i].get_name(),
                )
            )
        else:
            commanders[j].troops.append(
                Troop(
                    troops[i].get_kind(),
                    (troops[i].get_quantity() // count),
                    troops[i].get_level(),
                    troops[i].get_name(),
                )
            )
for i in range(100):
    print("\n")
print(
    " |Infantry         |Cavalry                |Archers                |Siege           "
)
for i in range(min(2, count)):
    troops_sorted_by_level = sorted(
        commanders[i].troops, key=Troop.get_level
    )  # Auxiliary list
    troop_total = 0
    if i == 0:
        print(
            "\n|   Commander ",
            commanders[i].get_name() + 1,
            "                           |  ",
            sep="",
        )
    else:
        print("\n| Other Commanders                      |  ")
    for j in range(n):
        if j % 4 == 0:
            print(
                "\n",
                troops_sorted_by_level[j].get_level(),
                "|",
                troops_sorted_by_level[j].get_name(),
                " ",
                troops_sorted_by_level[j].get_quantity(),
                sep="",
                end="",
            )
        else:
            print(
                " |",
                troops_sorted_by_level[j].get_name(),
                " ",
                troops_sorted_by_level[j].get_quantity(),
                sep="",
                end="",
            )
        troop_total += troops_sorted_by_level[j].get_quantity()
    print("\n| Total =", troop_total)
    troops_sorted_by_level.clear()
