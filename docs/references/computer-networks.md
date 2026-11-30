# Computer networks: references

The books come from the bibliography of the course on computer networks. Each ISBN-13 was found in the
records named under "Checked", for the edition given, and its check digit was computed again. Where a
record gives another publisher or city than the bibliography, the table says so.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `comer2007` | COMER, D. E. Redes de computadores e Internet. 4. ed. Porto Alegre: Bookman, 2007. | 978-85-60031-36-8 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788560031368) ("Redes de Computadores E Internet 4 Ed.", Bookman, 2007, this ISBN) and [Touché Livros](https://www.touchelivros.com.br/redes-de-computadores-e-internet/) (Bookman, 2007, this ISBN, no edition shown) | routing and UDP: [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md) |
| `forouzan2008` | FOROUZAN, B. A. Comunicação de dados e redes de computadores. 4. ed. McGraw-Hill, 2008. | 978-85-86804-88-5 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788586804885) (edição 4, McGraw Hill, 2008, this ISBN) and [Martins Fontes Paulista](https://www.martinsfontespaulista.com.br/comunicacao-de-dados-e-redes-de-computadores-554834/p) (4ª edição, 2008, McGraw Hill - Artmed, this ISBN); the bibliography gives no edition, and the records give no city | routing and UDP: [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md) |
| `kurose2010` | KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. São Paulo: Pearson Addison Wesley, 2010. | 978-85-88639-97-3 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788588639973) (edição 5, Pearson, 2010, this ISBN); the record gives no city | distance vectors, count to infinity and UDP: [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md) |
| `peterson2011` | PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011. | 978-0-12-385059-1 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9780123850591) (edição 5, Elsevier Science, 2011, this ISBN) and the [Elsevier shop](https://shop.elsevier.com/books/catalog/isbn/9780123850591) (5th edition, published March 2, 2011); the records give Elsevier as publisher, and the bibliography Morgan Kaufmann | routing and UDP: [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md) |
| `tanenbaum2011` | TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011. | 978-85-7605-924-0 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788576059240) (edição 5, Pearson Prentice Hall, 2011, this ISBN) and the [catalogue of the IFAC library](https://biblioteca.ifac.edu.br//bib/34576) (5. ed., Rio de Janeiro: Pearson, 2011, this ISBN, with David Wetherall as second author); the bibliography gives Rio de Janeiro: Campus as publisher | routing algorithms and distance vectors: [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md) |

## Papers

None yet.

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `posix2024` | THE OPEN GROUP; IEEE. The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). | <https://pubs.opengroup.org/onlinepubs/9799919799/>, Issue 8; the pages of [`socket`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/socket.html), [`htons`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/htons.html), [`sendto`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/sendto.html) and [`recvfrom`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/recvfrom.html) | 2026-11-30 | the calls of the socket of the [routing protocol](../../computer-networks/routing-protocol/README.md): [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md#udp-and-sockets) |
| `rfc768` | POSTEL, J. User Datagram Protocol. RFC 768 (STD 6). | <https://www.rfc-editor.org/info/rfc768>, August 1980, Internet Standard | 2026-11-30 | the UDP datagram: [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md#udp-and-sockets) |
| `rfc1058` | HEDRICK, C. Routing Information Protocol. RFC 1058. | <https://www.rfc-editor.org/info/rfc1058>, June 1988, Historic | 2026-11-30 | a distance-vector protocol in use, its infinity and split horizon: [distance-vector routing](../../computer-networks/notes/distance-vector-routing.md#count-to-infinity) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

None.
