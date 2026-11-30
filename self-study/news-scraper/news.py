# The news project will use the headlines code as a sketch to let the news be read in the terminal
sites = []


class News:
    id = 0  # Starts the id of the class News, for the choice of the user

    def __init__(self, headline, text, article_address):  # Constructor
        self.headline = headline
        self.text = text
        self.article_address = article_address  # Address of the article
        self.id = News.id  # Gives the id to the object created
        News.id += 1  # Increments the id


class Site:  # Class for the news sites
    id = 0  # Starts the id of the class Site.

    def __init__(self, name, address, h_class, h_tag, t_class, t_tag):
        self.name = name
        self.address = address  # Address of the site
        self.h_class = h_class  # HTML class where the headline is
        self.h_tag = h_tag  # HTML tag where the headline is
        self.t_class = t_class  # HTML class where the text is
        self.t_tag = t_tag  # HTML tag where the text is
        self.id = Site.id  # Gives an id to the site
        Site.id += 1  # Increments the id


""" 
Provisional function to create the objects of the news sites, because the sites differ (HTML).
"""


def provisional():
    sites.append(
        Site(
            "BBC Português",
            "https://www.bbc.com/portuguese",
            "title-link__title-text",
            "span",
            " ",
            " ",
        )
    )
    sites.append(
        Site(
            "G1 Noticias",
            "https://www.bbc.com/portuguese",
            "title-link__title-text",
            "span",
            " ",
            " ",
        )
    )
