# Distributed systems: references

The books come from the bibliography of the course on distributed computing. Each ISBN-13 was found in the records named
under "Checked", for the edition given, and its check digit was computed again. Where a record differs from the
bibliography, the table says so. The metadata of each DOI was read from Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `coulouris2007` | COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Porto Alegre: Bookman, 2007. | 978-85-60031-49-8 | 2026-12-02, [Google Books](https://books.google.com.br/books?vid=ISBN9788560031498) ("Sistemas Distribuídos - 4ed: Conceitos e Projeto", George Coulouris, Jean Dollimore, Tim Kindberg, Bookman, 2007, 784 páginas, this ISBN); the record gives no city, and the bibliography no edition | events, notifications and failure models: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) and the [broker](../../distributed-systems/pubsub-broker/README.md); peer-to-peer systems: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) and the [Chord simulation](../../distributed-systems/chord/README.md) |
| `liu2004` | LIU, M. L. Distributed Computing: Principles and Applications. Pearson/Addison Wesley, 2004. | 978-0-201-79644-5 | 2026-12-02, [Google Books](https://books.google.com.br/books?vid=ISBN9780201796445) (M. L. Liu, Pearson/Addison Wesley, 2004, 428 páginas, this ISBN) and [Open Library](https://openlibrary.org/isbn/9780201796445) (Addison Wesley, dated June 2, 2003, this ISBN) | the message paradigm: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |
| `tanenbaum2007` | TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. São Paulo: Pearson, 2007. | 978-85-7605-142-8 | 2026-12-02, [Google Books](https://books.google.com.br/books?vid=ISBN9788576051428) ("Sistemas distribuídos: princípios e paradgmas", Andrew S. Tanenbaum, edição 2, Pearson Educación, 2007, 402 páginas, this ISBN); the record names only the first author and gives no city, and the bibliography gives 2008 | message-oriented communication: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) and the [broker](../../distributed-systems/pubsub-broker/README.md); structured peer-to-peer architectures: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `eugster2003` | EUGSTER, P. T.; FELBER, P. A.; GUERRAOUI, R.; KERMARREC, A.-M. The many faces of publish/subscribe. ACM Computing Surveys, 35(2), 114–131, 2003. | 10.1145/857076.857078 | 2026-12-02, Crossref | what a broker decouples: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) and the [broker](../../distributed-systems/pubsub-broker/README.md) |
| `saltzer1984` | SALTZER, J. H.; REED, D. P.; CLARK, D. D. End-to-end arguments in system design. ACM Transactions on Computer Systems, 2(4), 277–288, 1984. | 10.1145/357401.357402 | 2026-12-02, Crossref | duplicates belong to the two ends: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |
| `akidau2015` | AKIDAU, T. et al. The dataflow model: a practical approach to balancing correctness, latency, and cost in massive-scale, unbounded, out-of-order data processing. Proceedings of the VLDB Endowment, 8(12), 1792–1803, 2015. | 10.14778/2824032.2824076 | 2026-12-02, Crossref | windows over the time of the events: [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |
| `karger1997` | KARGER, D. et al. Consistent hashing and random trees: distributed caching protocols for relieving hot spots on the World Wide Web. In: Proceedings of the 29th Annual ACM Symposium on Theory of Computing, 654–663, 1997. | 10.1145/258533.258660 | 2026-12-02, Crossref | consistent hashing: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) and the [Chord simulation](../../distributed-systems/chord/README.md) |
| `stoica2001` | STOICA, I.; MORRIS, R.; KARGER, D.; KAASHOEK, M. F.; BALAKRISHNAN, H. Chord: a scalable peer-to-peer lookup service for Internet applications. In: Proceedings of the 2001 Conference on Applications, Technologies, Architectures, and Protocols for Computer Communications (SIGCOMM), 149–160, 2001. | 10.1145/383059.383071 | 2026-12-02, Crossref | the first version of the protocol: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) and the [Chord simulation](../../distributed-systems/chord/README.md) |
| `stoica2003` | STOICA, I. et al. Chord: a scalable peer-to-peer lookup protocol for Internet applications. IEEE/ACM Transactions on Networking, 11(1), 17–32, 2003. | 10.1109/TNET.2002.808407 | 2026-12-02, Crossref | finger tables, stabilisation and lists of successors, and the example of the tests: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) and the [Chord simulation](../../distributed-systems/chord/README.md) |
| `zave2012` | ZAVE, P. Using lightweight modeling to understand Chord. ACM SIGCOMM Computer Communication Review, 42(2), 49–57, 2012. | 10.1145/2185376.2185383 | 2026-12-02, Crossref | the states from which the original protocol does not recover: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) |
| `zave2017` | ZAVE, P. Reasoning about identifier spaces: how to make Chord correct. IEEE Transactions on Software Engineering, 43(12), 1144–1156, 2017. | 10.1109/TSE.2017.2655056 | 2026-12-02, Crossref | a version of the protocol with a proof: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) and the [Chord simulation](../../distributed-systems/chord/README.md) |
| `decandia2007` | DECANDIA, G. et al. Dynamo: Amazon's highly available key-value store. In: Proceedings of the 21st ACM SIGOPS Symposium on Operating Systems Principles, 205–220, 2007. | 10.1145/1294261.1294281 | 2026-12-02, Crossref | virtual nodes and copies in a system in use: [Consistent hashing and Chord](../../distributed-systems/notes/consistent-hashing-and-chord.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `mqtt311` | BANKS, A.; GUPTA, R. (ed.). MQTT Version 3.1.1. OASIS Standard. | <https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html>, 29 October 2014 | 2026-12-02 | the packets, the topics and the delivery of the [broker](../../distributed-systems/pubsub-broker/README.md), and [Publish/subscribe and message delivery](../../distributed-systems/notes/publish-subscribe.md) |
| `fips180-4` | NATIONAL INSTITUTE OF STANDARDS AND TECHNOLOGY. Secure hash standard (SHS). | <https://doi.org/10.6028/NIST.FIPS.180-4>, FIPS 180-4, 2015 | 2026-12-02, Crossref | SHA-1, which gives the places on the ring: the [Chord simulation](../../distributed-systems/chord/README.md) |

## Datasets

None. The sensors of the [broker](../../distributed-systems/pubsub-broker/README.md) make their readings from a seed, and the
nodes and keys of the [Chord simulation](../../distributed-systems/chord/README.md) come from one too.

## Not verified yet

None.
