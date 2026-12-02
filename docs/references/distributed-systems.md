# Distributed systems: references

The books come from the bibliography of the course on distributed computing. Each ISBN-13 was found in the records named
under "Checked", for the edition given, and its check digit was computed again. Where a record differs from the
bibliography, the table says so. The metadata of each DOI was read from Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `coulouris2007` | COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Porto Alegre: Bookman, 2007. | 978-85-60031-49-8 | 2026-12-02, [Google Books](https://books.google.com.br/books?vid=ISBN9788560031498) ("Sistemas Distribuídos - 4ed: Conceitos e Projeto", George Coulouris, Jean Dollimore, Tim Kindberg, Bookman, 2007, 784 páginas, this ISBN); the record gives no city, and the bibliography no edition | events, notifications and failure models: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) and the [broker](../../distributed-systems/pubsub-broker/README.md) |
| `liu2004` | LIU, M. L. Distributed Computing: Principles and Applications. Pearson/Addison Wesley, 2004. | 978-0-201-79644-5 | 2026-12-02, [Google Books](https://books.google.com.br/books?vid=ISBN9780201796445) (M. L. Liu, Pearson/Addison Wesley, 2004, 428 páginas, this ISBN) and [Open Library](https://openlibrary.org/isbn/9780201796445) (Addison Wesley, dated June 2, 2003, this ISBN) | the message paradigm: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |
| `tanenbaum2007` | TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. São Paulo: Pearson, 2007. | 978-85-7605-142-8 | 2026-12-02, [Google Books](https://books.google.com.br/books?vid=ISBN9788576051428) ("Sistemas distribuídos: princípios e paradgmas", Andrew S. Tanenbaum, edição 2, Pearson Educación, 2007, 402 páginas, this ISBN); the record names only the first author and gives no city, and the bibliography gives 2008 | message-oriented communication: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) and the [broker](../../distributed-systems/pubsub-broker/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `eugster2003` | EUGSTER, P. T.; FELBER, P. A.; GUERRAOUI, R.; KERMARREC, A.-M. The many faces of publish/subscribe. ACM Computing Surveys, 35(2), 114–131, 2003. | 10.1145/857076.857078 | 2026-12-02, Crossref | what a broker decouples: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) and the [broker](../../distributed-systems/pubsub-broker/README.md) |
| `saltzer1984` | SALTZER, J. H.; REED, D. P.; CLARK, D. D. End-to-end arguments in system design. ACM Transactions on Computer Systems, 2(4), 277–288, 1984. | 10.1145/357401.357402 | 2026-12-02, Crossref | duplicates belong to the two ends: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |
| `akidau2015` | AKIDAU, T. et al. The dataflow model: a practical approach to balancing correctness, latency, and cost in massive-scale, unbounded, out-of-order data processing. Proceedings of the VLDB Endowment, 8(12), 1792–1803, 2015. | 10.14778/2824032.2824076 | 2026-12-02, Crossref | windows over the time of the events: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `mqtt311` | BANKS, A.; GUPTA, R. (ed.). MQTT Version 3.1.1. OASIS Standard. | <https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html>, 29 October 2014 | 2026-12-02 | the packets, the topics and the delivery of the [broker](../../distributed-systems/pubsub-broker/README.md), and [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |

## Datasets

None. The sensors of the [broker](../../distributed-systems/pubsub-broker/README.md) make their readings from a seed.

## Not verified yet

None.
