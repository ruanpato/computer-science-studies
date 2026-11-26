medal_table = {}  # Python dictionary


def add_medals(country, medals):
    if country not in medal_table:  # Adds the country to the table if it is not there
        medal_table[country] = medals
    else:
        total = tuple()  # Builds a tuple for the sum
        for i, j in zip(medal_table[country], medals):
            total += (i + j,)
        medal_table[country] = total


while 1:
    try:
        input()  # Event
        add_medals(input(), (1, 0, 0))  # Gold medal
        add_medals(input(), (0, 1, 0))  # Silver medal
        add_medals(input(), (0, 0, 1))  # Bronze medal
    except EOFError:
        break

by_medals = {}  # Python dictionary
for i, j in sorted(medal_table.items()):
    if j not in by_medals:
        by_medals[j] = [i]
    else:
        by_medals[j].append(i)

print("Quadro de Medalhas")
for i, j in sorted(by_medals.items())[::-1]:
    for h in j:
        print("{} {} {} {}".format(h, i[0], i[1], i[2]))
