# BBC headlines
import requests
from bs4 import BeautifulSoup

headlines = []
n = 0
sites = []
p_type = []  # To parser/scrap the page
p_class = []  # To parser/scrap the page

while True:  # Emulate Do while
    print("Choose\n-> ", end="")
    opt = input()
    if opt.lower() == "help":  # Compares with the characters in lower case
        print(f"{'_' * 110} \n")
        print(f"\033[32m\n{' Help ':^110}\033[m")
        print(f"{'_' * 110} \n")
        print(
            "Type:\n-> 'br' to only pt-br news\n-> 'us' to only en-us news\n-> 'tech' to only tech news\n-> '$' to economy news\n-> 'clear' or 'cls' to 'clean' the screen\nWarnings:\n - example: ('br-tech' to only pt-br tech news or 'us-tech' to only en-us tech news"
        )
        print(f"{'_' * 110} \n")
    if opt.lower() == "cls" or opt.lower() == "clear":
        print(f"{' ' * 112345}")
    if opt.lower() == "br":
        n = n + 1
        sites = ["https://www.bbc.com/portuguese", "https://g1.globo.com/"]
        p_type = ["span", "a"]
        p_class = ["title-link__title-text", "feed-post-link"]
        break

print(f"{'_' * 110} \n")
for i in range(0, n + 1):
    request = requests.get(sites[i])
    soup = BeautifulSoup(request.text, "html.parser")
    info = soup.find_all(p_type[i], class_=p_class[i])

    for text in info:
        headlines.append(text.get_text().split("\n"))
    name = sites[i]
    name = name.replace(".com", " ")
    name = name.replace("https://", "")
    name = name.replace("http://.", "")
    name = name.replace("www.", "")
    name = name.replace("/", "")
    name = "Headlines: " + name
    print(f"\033[31m\n{name.upper():^110}\033[m")
    print(f"{'_' * 110} \n")

    for headline in headlines:
        aux = headline
        print("->", aux[0])

    headlines.clear()
    print(f"{'_' * 110} \n")
