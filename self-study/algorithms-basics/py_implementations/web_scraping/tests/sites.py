"""Builds the news sites and two news items of noticias/noticias.py and prints their fields."""

import runpy

module = runpy.run_path("noticias/noticias.py")
module["provisorio"]()
for site in module["sites"]:
    print(vars(site))
for item in (module["Noticia"]("m1", "t1", "e1"), module["Noticia"]("m2", "t2", "e2")):
    print(vars(item))
