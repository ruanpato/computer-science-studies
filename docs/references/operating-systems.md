# Operating systems: references

The books come from the bibliography of the course on operating systems. Each ISBN-13 was found in the
records named under "Checked", for the edition given, and its check digit was computed again. Where a
record gives another year or publisher than the bibliography, the table says so.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `silberschatz2010` | SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. Rio de Janeiro: LTC, 2010. | 978-85-216-1747-1 | 2026-11-29, [Google Books](https://books.google.com.br/books?vid=ISBN9788521617471) (edição 8, LTC, 2010, this ISBN) and [Estante Virtual](https://www.estantevirtual.com.br/livro/fundamentos-de-sistemas-operacionais-0V4-0760-000-BK) (8ª edição, LTC, 2010) | synchronisation between threads and deadlocks: [synchronising threads](../../operating-systems/notes/synchronisation.md); CPU scheduling: [CPU scheduling](../../operating-systems/notes/cpu-scheduling.md) |
| `oliveira2010` | OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Porto Alegre: Bookman, 2010. (Série Livros Didáticos Informática UFRGS, v. 11). | 978-85-7780-521-1 | 2026-11-29, [Google Books](https://books.google.com.br/books?vid=ISBN9788577805211) (edição 4, Bookman, 2010, volume 11 of the series) and [Martins Fontes Paulista](https://www.martinsfontespaulista.com.br/sistemas-operacionais---vol--11-622406/p) (4ª edição, 2010, Bookman); the records give no city, and the bibliography gives São Paulo: Bookman Companhia | synchronisation between threads and deadlocks: [synchronising threads](../../operating-systems/notes/synchronisation.md); CPU scheduling: [CPU scheduling](../../operating-systems/notes/cpu-scheduling.md) |
| `tanenbaum2010` | TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. São Paulo: Prentice-Hall do Brasil, 2010. | 978-85-7605-237-1 | 2026-11-29, [Google Books](https://books.google.com.br/books?vid=ISBN9788576052371) (edição 3, Prentice-Hall do Brasil, 2010, this ISBN); [Travessa](https://www.travessa.com.br/sistemas-operacionais-modernos-3-ed-2009/artigo/37ec388d-8cf1-4410-87a2-cb473b1bcfef) gives the same ISBN as the 3rd edition by Pearson, 2009 | synchronisation between threads and deadlocks: [synchronising threads](../../operating-systems/notes/synchronisation.md); CPU scheduling: [CPU scheduling](../../operating-systems/notes/cpu-scheduling.md) |
| `tanenbaum2008` | TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Porto Alegre: Bookman, 2008. | 978-85-7780-057-5 | 2026-11-29, the [Grupo A shop](https://loja.grupoa.com.br/sistemas-operacionais-proj-e-implementacao-3ed-9788577800575-p992675) (3rd edition, Bookman, 2008, this ISBN) and [Travessa](https://www.travessa.com.br/sistemas-operacionais-projeto-e-implementacao/artigo/e73f5a53-6ed4-4eff-8cb6-3a8959cbb5ba) (3ª edição, Bookman, 2008) | synchronisation between threads and deadlocks: [synchronising threads](../../operating-systems/notes/synchronisation.md) |

## Papers

Each DOI was resolved at doi.org, and its authors, title, year and pages come from Crossref.

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `little1961` | LITTLE, J. D. C. A proof for the queuing formula: L = λW. Operations Research, 9(3), 383–387, 1961. | 10.1287/opre.9.3.383 | 2026-12-02, doi.org and Crossref | the length of the ready queue and the waiting time: [CPU scheduling](../../operating-systems/notes/cpu-scheduling.md) |
| `schrage1968` | SCHRAGE, L. A proof of the optimality of the shortest remaining processing time discipline. Operations Research, 16(3), 687–690, 1968. | 10.1287/opre.16.3.687 | 2026-12-02, doi.org and Crossref, which call it a letter to the editor | the shortest average waiting time: [CPU scheduling](../../operating-systems/notes/cpu-scheduling.md) and the [CPU scheduling simulator](../../operating-systems/cpu-scheduling/README.md) |
| `steele2014` | STEELE, G. L.; LEA, D.; FLOOD, C. H. Fast splittable pseudorandom number generators. In: Proceedings of the 2014 ACM International Conference on Object Oriented Programming Systems Languages & Applications (OOPSLA), 453–472, 2014. | 10.1145/2660193.2660195 | 2026-12-02, doi.org and Crossref | SplitMix, the generator of the random workloads: [CPU scheduling simulator](../../operating-systems/cpu-scheduling/README.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `posix2024` | THE OPEN GROUP; IEEE. The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). | <https://pubs.opengroup.org/onlinepubs/9799919799/>, Issue 8; the pages of [`pthread_mutex_lock`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_mutex_lock.html) (with `trylock` and `unlock`), [`sem_init`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/sem_init.html), [`sem_wait`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/sem_wait.html), [`pthread_cond_wait`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_cond_wait.html) and [`pthread_barrier_wait`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/pthread_barrier_wait.html) | 2026-11-29 | what each call of the programs does: [synchronising threads](../../operating-systems/notes/synchronisation.md) and the works of [operating systems](../../operating-systems/README.md) |
| `valgrind` | VALGRIND DEVELOPERS. Valgrind User Manual: Helgrind, a thread error detector; Memcheck, a memory error detector. | <https://valgrind.org/docs/manual/hg-manual.html> and <https://valgrind.org/docs/manual/mc-manual.html>, which show no version; the `c-cpp` image runs Valgrind 3.24 | 2026-11-29 | the checks under Helgrind and Memcheck in the tests of the [operating systems](../../operating-systems/README.md) works |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

None.
