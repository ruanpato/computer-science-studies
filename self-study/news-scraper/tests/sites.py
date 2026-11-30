"""Builds the news sites and two news items of news.py and prints their fields."""

import runpy

module = runpy.run_path("news.py")
module["provisional"]()
for site in module["sites"]:
    print(vars(site))
for item in (module["News"]("m1", "t1", "e1"), module["News"]("m2", "t2", "e2")):
    print(vars(item))
