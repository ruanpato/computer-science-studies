# Computer organization: references

The books come from the bibliography of the courses on digital systems and on computer organization, and
from the old notes of the MIPS work, with the RISC-V edition of Patterson and Hennessy for the RISC-V
work. Each ISBN-13 was found in the record named under "Checked", for the
edition given, and its check digit was computed again. Where that record gives another year or publisher
than the bibliography, the table follows the record.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `ashenden2008` | ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Amsterdam; Boston: Morgan Kaufmann/Elsevier, 2008. | 978-1-55860-865-8 | 2026-11-28, [Open Library](https://openlibrary.org/isbn/9781558608658) (2008, Morgan Kaufmann/Elsevier, this ISBN) and the [Elsevier shop](https://shop.elsevier.com/books/the-students-guide-to-vhdl/ashenden/978-1-55860-865-8) (2nd edition, 2008) | VHDL: entities, architectures, signals and testbenches: [combinational circuits](../../computer-organization/notes/combinational-circuits.md) |
| `damore2005` | D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. Rio de Janeiro: LTC, 2005. | 978-85-216-1452-4 | 2026-11-28, [Open Library](https://openlibrary.org/isbn/9788521614524) (1st edition, 2005, LTC) | VHDL for combinational circuits, in Portuguese: [combinational circuits](../../computer-organization/notes/combinational-circuits.md), [carry lookahead](../../computer-organization/notes/carry-lookahead.md) |
| `monteiro2007` | MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007. | 978-85-216-1973-4 | 2026-11-28, catalogue record of [Minha Biblioteca](https://minhabiblioteca.com.br/catalogo/livro/73364/introdu-o-organiza-o-de-computadores) (5. ed., LTC, 2007, printed ISBN); the bibliography gives 2011 | the organisation of a computer, number systems and instructions; the memory subsystem and cache memory: [cache memory](../../computer-organization/notes/cache-memory.md) |
| `patterson2005` | PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005. | 978-85-352-1521-2 | 2026-11-28, [Open Library](https://openlibrary.org/isbn/9788535215212) (3rd edition, 2005, Campus) | the MIPS instructions, their formats and the calling convention; addition and carry lookahead; the memory hierarchy and caches: [MIPS calling convention](../../computer-organization/notes/mips-calling-convention.md), [carry lookahead](../../computer-organization/notes/carry-lookahead.md), [cache memory](../../computer-organization/notes/cache-memory.md), [cache simulator](../../computer-organization/cache-simulator/README.md) |
| `stallings2010` | STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010. | 978-85-7605-564-8 | 2026-11-28, catalogue of the [IFAC library](https://biblioteca.ifac.edu.br//bib/30736) (8. ed., Pearson, 2010) | computer organisation and instruction sets; cache mapping, replacement and write policies: [cache memory](../../computer-organization/notes/cache-memory.md), [cache simulator](../../computer-organization/cache-simulator/README.md) |
| `tanenbaum2007` | TANENBAUM, Andrew S. Organização estruturada de computadores. 5. ed. São Paulo: Pearson Prentice Hall, 2007. | 978-85-7605-067-4 | 2026-11-28, [Open Library](https://openlibrary.org/isbn/9788576050674) (5. ed., Pearson Prentice Hall, 2007); the bibliography gives Prentice-Hall do Brasil, Rio de Janeiro, 2006 | the levels of a computer, from the digital logic up; cache memory in the memory of a computer: [cache memory](../../computer-organization/notes/cache-memory.md) |
| `patterson2021` | PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. | 978-0-12-820331-6 | 2026-11-30, [Open Library](https://openlibrary.org/isbn/9780128203316) (RISC-V Edition, 2nd edition, 2021, Elsevier Science & Technology/Morgan Kaufmann, this ISBN) and the [Elsevier shop](https://shop.elsevier.com/books/computer-organization-and-design-risc-v-edition/patterson/978-0-12-820331-6) (2nd edition, published December 11, 2020) | the RV32I instructions and their formats, procedure calls, the stack and multiplication by shifts and adds: [RISC-V: memory access, recursion and the stack](../../computer-organization/notes/riscv-memory-and-recursion.md) |
| `hennessy2014` | HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed. Rio de Janeiro: Elsevier, 2014. | 978-85-352-6122-6 | 2026-11-28, the [Elsevier shop](https://shop.elsevier.com/books/arquitetura-de-computadores/hennessy/978-85-352-6122-6) (5th edition, 2014) and [Open Library](https://openlibrary.org/isbn/9788535261226) (2014, Elsevier, this ISBN) | the MIPS instruction set; the review of the memory hierarchy, the average access time and the three kinds of misses: [MIPS calling convention](../../computer-organization/notes/mips-calling-convention.md), [cache memory](../../computer-organization/notes/cache-memory.md), [cache simulator](../../computer-organization/cache-simulator/README.md) |

## Papers

None yet.

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `mars45` | SANDERSON, Pete; VOLLMAR, Kenneth. MARS: MIPS Assembler and Runtime Simulator. | <https://dpetersanderson.github.io/>, release 4.5 of August 2014; its help lists the system calls | 2026-11-28 | the simulator of the [MIPS work](../../computer-organization/mips/README.md); the system calls of the [MIPS calling convention](../../computer-organization/notes/mips-calling-convention.md) |
| `rars16` | RARS: RISC-V Assembler and Runtime Simulator. | <https://github.com/TheThirdOne/rars>, release 1.6; the `riscv` image runs it, with `rars-trace`; its wiki page [Environment Calls](https://github.com/TheThirdOne/rars/wiki/Environment-Calls) lists the system calls and says the number of the call goes in `a7` | 2026-11-30 | the simulator of the [RISC-V work](../../computer-organization/riscv/README.md) and the one that records the [memory-access traces](../../computer-organization/cache-simulator/traces/README.md); the system calls of [RISC-V: memory access, recursion and the stack](../../computer-organization/notes/riscv-memory-and-recursion.md) |
| `riscv-unpriv` | RISC-V International. The RISC-V Instruction Set Manual: unprivileged ISA. | <https://docs.riscv.org/reference/isa/unpriv/unpriv-index.html>, version 20260120 (January 2026), listed in the [ratified library](https://docs.riscv.org/reference/home/index.html) | 2026-11-30 | the definition of RV32I and of the M extension: [RISC-V: memory access, recursion and the stack](../../computer-organization/notes/riscv-memory-and-recursion.md) |
| `riscv-psabi` | RISC-V International. RISC-V ELF psABI: RISC-V Calling Conventions. | <https://github.com/riscv-non-isa/riscv-elf-psabi-doc/blob/master/riscv-cc.adoc>; the newest snapshot on the [releases page](https://github.com/riscv-non-isa/riscv-elf-psabi-doc/releases) is the draft of 2026-11-16 | 2026-11-30 | the register names, the saved registers and the alignment of `sp`: [RISC-V: memory access, recursion and the stack](../../computer-organization/notes/riscv-memory-and-recursion.md) |
| `ghdl` | GHDL. GHDL documentation. | <https://ghdl.github.io/ghdl/>, which shows 6.1.0; the `vhdl` image runs GHDL 5.0.1 | 2026-11-28 | the simulator of the [digital systems](../../computer-organization/digital-systems/README.md) work |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

- HARRIS, David M.; HARRIS, Sarah L. Digital Design and Computer Architecture. Rio de Janeiro: Elsevier,
  2007.
- TOCCI, Ronald; WIDMER, Neal; MOSS, Gregory. Sistemas Digitais: princípios e aplicações. 10. ed. São
  Paulo: Pearson, 2007.
