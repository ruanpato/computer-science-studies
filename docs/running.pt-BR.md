[English](running.md) · **Português**

# Como rodar o código

Este guia leva uma máquina sem nada instalado até um teste de um trabalho passando, e de volta a uma máquina
sem nada deste repositório. Todo trabalho roda num container, então os únicos requisitos são o Git e um motor
de containers: Docker ou Podman.

**O que foi conferido, e onde.** Todos os comandos deste repositório (`./run`, `run.ps1`, os serviços, os
comandos de limpeza) rodaram no Windows 11, pelo Git Bash e pelo Windows PowerShell 5.1, com dois motores: o
Docker Desktop 29.9.3 com o Docker Compose 5.7.1, e o Podman 5.8.10 numa máquina sem root sobre o WSL 2, cujo
`podman compose` chamou esse mesmo Docker Compose. O Podman foi instalado para este guia com os comandos de
Windows da seção 2. Os outros passos de instalação, e todos os passos no Linux e no macOS, vêm da documentação
oficial indicada em cada passo e não foram executados; a máquina com Windows já tinha o WSL 2, o Docker
Desktop e o Git instalados.

## 1. O que é preciso

- **Git**, para baixar o código.
- **Um motor de containers**: Docker (Docker Engine no Linux, Docker Desktop no macOS e no Windows) ou Podman.
  Os serviços dos trabalhos de banco de dados e de web também precisam do Compose: o plugin Compose do
  Docker, ou o `podman compose` com um provedor instalado.
- **Espaço em disco**: só são construídas as imagens dos trabalhos que você roda. Todas juntas, com as
  imagens dos serviços, ocupam cerca de 16 GB; a maior é a `haskell`, com 5,2 GB. O
  [containers/README.pt-BR.md](../containers/README.pt-BR.md) lista cada imagem e as suas versões.

## 2. Instalar um motor de containers

### Linux

- **Docker**: instale o Docker Engine e o plugin Compose da sua distribuição, seguindo
  <https://docs.docker.com/engine/install/>. Depois, ou ponha o seu usuário no grupo `docker`, como em
  <https://docs.docker.com/engine/install/linux-postinstall/>, o que dá a esse usuário acesso equivalente ao
  de root na máquina, ou use o modo rootless, <https://docs.docker.com/engine/security/rootless/>.
- **Podman**: instale pelo gerenciador de pacotes (<https://podman.io/docs/installation>). Ele roda sem root
  e não precisa de serviço. Para os serviços, instale também um provedor de compose (`podman-compose` ou o
  Docker Compose).

```sh
docker run --rm hello-world     # ou: podman run --rm hello-world
```

### macOS

- **Docker**: instale o Docker Desktop (<https://docs.docker.com/desktop/>) e abra uma vez.
- **Podman**: instale o Podman (<https://podman.io/docs/installation>, ou o Podman Desktop em
  <https://podman-desktop.io/>) e um provedor de compose, e depois crie e ligue a máquina virtual em que ele
  roda:

```sh
podman machine init
podman machine start
```

No Docker Desktop e na máquina do Podman, dê à máquina virtual disco suficiente para as imagens que você vai
construir (seção 1).

### Windows

Os dois motores rodam containers Linux numa máquina virtual, sobre o WSL 2 ou o Hyper-V.

1. Instale o WSL 2, num PowerShell aberto como administrador, e reinicie quando ele pedir
   (<https://learn.microsoft.com/windows/wsl/install>):

   ```powershell
   wsl --install
   ```

2. Instale o **Docker Desktop** (<https://docs.docker.com/desktop/>) e mantenha o back end WSL 2, o padrão.
   No Windows Pro, Enterprise e Education, o Docker Desktop pode usar o Hyper-V no lugar dele. Ou instale o
   **Podman**, pelo `winget` ou pelo Podman Desktop (<https://podman-desktop.io/>), e crie a máquina dele
   sobre o WSL 2:

   ```powershell
   winget install --id RedHat.Podman --exact
   podman machine init
   podman machine start
   ```

   Abra um terminal novo depois da instalação, para o `podman` entrar no `PATH`. O `podman compose` usa um
   provedor de compose que encontrar na máquina, como o Docker Compose do Docker Desktop, ou o
   `podman-compose`.
3. Instale o **Git for Windows** (<https://git-scm.com/downloads/win>). Ele traz o Git Bash, onde o `./run`
   funciona como no Linux. Sem ele, o `run.ps1` faz o mesmo pelo PowerShell.

```powershell
docker run --rm hello-world
```

## 3. Baixar o código

```sh
git clone https://github.com/ruanpato/computer-science-studies.git
cd computer-science-studies
```

O repositório guarda os arquivos de texto com fim de linha LF (`.gitattributes`), então os scripts que rodam
dentro dos containers funcionam qualquer que seja o valor de `core.autocrlf`.

## 4. A primeira execução

```sh
./run --list                                                     # cada trabalho e a sua toolchain
./run algorithms-and-data-structures/programming-fundamentals test
```

O primeiro teste de uma toolchain constrói a imagem dela, o que leva alguns minutos e baixa a imagem base; as
execuções seguintes começam em segundos. O teste termina com um resumo como
`38 programs passed, 0 failed, 0 skipped.`

No Windows PowerShell, o Windows não roda scripts por padrão. Rode o `run.ps1` pelo PowerShell com a política
liberada só para aquela chamada:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1 algorithms-and-data-structures/programming-fundamentals test
```

O `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` deixa o `.\run.ps1` rodar direto dali em diante; ele
muda uma configuração do seu usuário, então a escolha é sua.

## 5. Comandos do dia a dia

| Comando | O que faz |
|---|---|
| `./run <pasta> test` | constrói o trabalho e roda os testes |
| `./run <pasta> run [args...]` | roda o programa, com o teclado ou a entrada do pipe ligados e os argumentos repassados |
| `./run <pasta> demo` | reproduz uma sessão roteirizada do trabalho, sem entrada |
| `./run <pasta> shell` | abre um shell na imagem do trabalho, na pasta dele |
| `./run <pasta> build` / `clean` | constrói o trabalho, ou apaga o que a construção gravou no `build/` dele |
| `./run --all test` | testa todos os trabalhos e imprime um resumo |
| `./run --stop-services` | para os serviços, mantendo os dados |
| `./run --help` | todos os comandos e opções |

O `run` dá ao programa a entrada que chega por pipe. No Linux, no macOS e no Git Bash:

```sh
echo "3233 17 2790" | ./run security/rsa run                     # imprime 65
./run security/rsa run < security/rsa/tests/cases/textbook.in    # a mesma entrada, de um arquivo: imprime 65
```

No PowerShell do Windows, que não tem `<`, o `Get-Content` manda um arquivo pelo pipe:

```powershell
"3233 17 2790" | .\run.ps1 security/rsa run                                    # imprime 65
Get-Content security\rsa\tests\cases\textbook.in | .\run.ps1 security/rsa run    # imprime 65
```

Sem pipe, o programa lê o teclado. O `run.ps1` dá ao programa cada objeto do pipe como uma linha de texto
UTF-8 terminada em LF, os mesmos bytes que o `./run` dá no Linux e no macOS, qualquer que seja a
codificação do console. Ele começa o programa depois que o PowerShell leu toda a entrada do pipe, então um
programa que responde linha a linha, ou uma entrada que não é texto, precisa do `./run`.

O `--no-color` (ou `NO_COLOR=1`) dá uma saída sem cores. Com os dois motores instalados,
`CONTAINER_ENGINE=podman` ou `CONTAINER_ENGINE=docker` escolhe um. Os containers não têm rede, a não ser que
o `work.toml` do trabalho peça, e só enxergam o repositório, montado em `/work`, e o cache de dependências da
imagem, nas imagens que têm um.

Um trabalho que lista serviços no `work.toml` (um banco de dados, o broker MQTT, o servidor web) sobe esses
serviços antes de rodar; o [containers/README.pt-BR.md](../containers/README.pt-BR.md#serviços) descreve cada
um. O servidor web responde em <http://127.0.0.1:8080/> enquanto está no ar.

## 6. Rodar um trabalho na máquina

O README de cada trabalho tem uma seção "Na máquina" com os pacotes e os comandos para Linux, macOS e
Windows, e diz em qual deles os comandos foram conferidos. São os mesmos comandos que o container roda, do
`work.toml` do trabalho, então uma execução na máquina que passa dá o mesmo resultado.

## 7. Limpeza

Na raiz do repositório, nesta ordem:

```sh
./run --reset-services     # para os serviços e apaga os volumes de dados e a rede deles
./run --clean-images       # remove as imagens construídas aqui e os caches de dependências
```

O `--clean-images` remove as imagens com o rótulo `io.github.ruanpato.computer-science-studies.toolchain` e
os volumes chamados `computer-science-studies-cache-<imagem>`, e nada mais.

As imagens base de onde as construções partem e as imagens dos serviços foram baixadas por digest, e podem
ser usadas por outros projetos também. Para remover essas também, liste-as a partir dos arquivos do
repositório:

```sh
grep -ho '[a-z0-9.-]*\.io/[^ ]*@sha256:[0-9a-f]*' compose.yaml containers/*/Containerfile | sort -u | xargs docker image rm
```

```powershell
Select-String -Path compose.yaml, containers\*\Containerfile -Pattern '[a-z0-9.-]+\.io/\S+@sha256:[0-9a-f]+' -AllMatches |
    ForEach-Object { $_.Matches.Value } | Sort-Object -Unique | ForEach-Object { docker image rm $_ }
```

Uma imagem que não está na máquina dá a mensagem "No such image", que pode ser ignorada.

O cache de construção não se separa por projeto. O `docker builder prune` esvazia o cache inteiro, então
outros projetos constroem mais devagar na próxima vez, mas não perdem nada; o Podman guarda camadas
intermediárias como imagens sem nome, que o `podman image prune` remove de todos os projetos. Pule este passo
se isso importa para você.

Por fim, apague a pasta do clone, que guarda as pastas `build/` dos trabalhos. Com o Podman, use `podman` no
lugar de `docker` nos comandos acima.

## 8. Diferenças conhecidas

### Docker e Podman

- O Podman roda containers sem root. O `./run` acrescenta `--userns=keep-id`, então os arquivos que um
  trabalho grava no repositório pertencem ao seu usuário.
- No macOS e no Windows, o Podman roda numa máquina que o `podman machine start` precisa ligar depois de
  cada reinício; o Docker Desktop liga a dele quando abre. O `./run` diz qual dos dois não está rodando.
- O `podman compose` precisa de um provedor de compose instalado. Os serviços foram testados com o Docker
  Compose, chamado pelo Docker e pelo `podman compose`; o `podman-compose` não foi experimentado.
- Com o Docker Desktop rodando, o `podman machine start` avisa que não conseguiu o pipe da API do Docker. O
  comando `podman` funciona do mesmo jeito, e o `./run` usa ele diretamente.

### Linux, macOS e Windows

- **Linux**: as imagens são construídas com os ids do seu usuário e grupo (`USER_UID`, `USER_GID`), então o
  que um trabalho grava em `build/` pertence a você.
- **macOS e Windows**: o motor roda numa máquina virtual, e o repositório chega a ela por uma pasta
  compartilhada, mais lenta que um disco Linux para construções com muitos arquivos pequenos. No Windows, um
  clone dentro do sistema de arquivos do WSL (por exemplo em `~` numa distribuição Ubuntu) é mais rápido que
  um em `C:\`.
- **Windows**: o `./run` funciona pelo Git Bash, e o `run.ps1` pelo PowerShell; os dois constroem as mesmas
  imagens e as compartilham. O PowerShell precisa da política de execução da seção 4.
- **Processadores**: as imagens foram construídas e testadas em x86-64. Em máquinas ARM, como os Macs com
  Apple silicon, elas não foram experimentadas.
