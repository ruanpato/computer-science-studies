"""Search over the headlines that self-study/news-scraper prints.

capture     the output of the scraper, and how to run it and keep what it prints
collection  captures turned into a file of headlines that ptindex can index
engine      ranked answers, also for a query whose last word is not finished
similar     headlines that tell the same news, and how well they are found
measure     precision at k, the parameters of BM25 and the steps of the analysis on judged queries
live        the interface that searches while a query is typed, without the terminal
keyboard    the terminal: keys in, screens out
"""
