**English** · [Português](running.pt-BR.md)

# Running the code

This guide takes a machine with nothing installed to a passing test of a work, and back to a machine with
nothing of this repository left on it. Every work runs in a container, so the only requirements are Git and a
container engine: Docker or Podman.

**What was checked, and where.** Every command of this repository (`./run`, `run.ps1`, the services, the
clean-up commands) was run on Windows 11, from Git Bash and from Windows PowerShell 5.1, with two engines:
Docker Desktop 29.9.3 with Docker Compose 5.7.1, and Podman 5.8.10 in a rootless machine on WSL 2, whose
`podman compose` called that same Docker Compose. Podman was installed for this guide with the Windows
commands of section 2. The other install steps, and every step on Linux and macOS, come from the official
documentation linked in each step and were not run; the Windows machine already had WSL 2, Docker Desktop
and Git installed. The check with Podman is from 26 November 2026; the images `c-cpp`, `haskell`, `java`, `mips`,
`node`, `python` and `riscv` changed after it, and their present versions ran only under Docker.

## 1. What you need

- **Git**, to get the code.
- **A container engine**: Docker (Docker Engine on Linux, Docker Desktop on macOS and Windows) or Podman.
  The services of the database and web works also need Compose: the Compose plugin of Docker, or
  `podman compose` with a provider installed.
- **Disk space**: only the images of the works you run are built. All of them together, with the service
  images, take about 20 GB; the largest is `haskell`, at 5.4 GB. [containers/README.md](../containers/README.md)
  lists each image and its versions.

## 2. Install a container engine

### Linux

- **Docker**: install Docker Engine and the Compose plugin for your distribution, following
  <https://docs.docker.com/engine/install/>. Then either add your user to the `docker` group, as in
  <https://docs.docker.com/engine/install/linux-postinstall/>, which gives that user root-level access to the
  machine, or use rootless mode, <https://docs.docker.com/engine/security/rootless/>.
- **Podman**: install it from the package manager (<https://podman.io/docs/installation>). It runs without
  root and needs no service. For the services, install a compose provider as well (`podman-compose` or
  Docker Compose).

```sh
docker run --rm hello-world     # or: podman run --rm hello-world
```

### macOS

- **Docker**: install Docker Desktop (<https://docs.docker.com/desktop/>) and open it once.
- **Podman**: install Podman (<https://podman.io/docs/installation>, or Podman Desktop from
  <https://podman-desktop.io/>) and a compose provider, then create and start the virtual machine it runs in:

```sh
podman machine init
podman machine start
```

On Docker Desktop and on the Podman machine, give the virtual machine enough disk for the images you will
build (section 1).

### Windows

Both engines run Linux containers in a virtual machine, under WSL 2 or Hyper-V.

1. Install WSL 2, in a PowerShell opened as administrator, and restart when asked
   (<https://learn.microsoft.com/windows/wsl/install>):

   ```powershell
   wsl --install
   ```

2. Install **Docker Desktop** (<https://docs.docker.com/desktop/>) and keep the WSL 2 back end, its default.
   On Windows Pro, Enterprise and Education, Docker Desktop can use Hyper-V instead. Or install **Podman**,
   with `winget` or with Podman Desktop (<https://podman-desktop.io/>), and create its machine on WSL 2:

   ```powershell
   winget install --id RedHat.Podman --exact
   podman machine init
   podman machine start
   ```

   Open a new terminal after the install, so that `podman` is on the `PATH`. `podman compose` uses a compose
   provider it finds on the machine, such as the Docker Compose of Docker Desktop, or `podman-compose`.
3. Install **Git for Windows** (<https://git-scm.com/downloads/win>). It brings Git Bash, where `./run` works
   as on Linux. Without it, `run.ps1` does the same from PowerShell.

```powershell
docker run --rm hello-world
```

## 3. Get the code

```sh
git clone https://github.com/ruanpato/computer-science-studies.git
cd computer-science-studies
```

The repository keeps its text files with LF line endings (`.gitattributes`), so the scripts that run inside
the containers work whatever `core.autocrlf` is set to.

## 4. The first run

```sh
./run --list                                                     # every work and its toolchain
./run algorithms-and-data-structures/programming-fundamentals test
```

The first test of a toolchain builds its image, which takes a few minutes and downloads its base image; the
next runs start in seconds. The test ends with a summary such as `38 programs passed, 0 failed, 0 skipped.`

On Windows PowerShell, Windows does not run scripts by default. Run `run.ps1` through PowerShell with the
policy for that one call:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1 algorithms-and-data-structures/programming-fundamentals test
```

`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` lets `.\run.ps1` run directly from then on; it changes a
setting of your user, so it is your call.

## 5. Daily commands

| Command | What it does |
|---|---|
| `./run <folder> test` | builds the work and runs its tests |
| `./run <folder> run [args...]` | runs the program, with the keyboard or the piped input attached and the arguments passed on |
| `./run <folder> demo` | plays a scripted session of the work, without input |
| `./run <folder> shell` | opens a shell in the image of the work, in its folder |
| `./run <folder> build` / `clean` | builds the work, or removes what the build wrote in its `build/` |
| `./run --all test` | tests every work and prints a summary |
| `./run --changed test [commit]` | tests only the works that the changes since a commit affect, with the files not committed yet; without a commit, since `origin/main` |
| `./run --changed list [commit]` | shows those works, and why each one is there, without running them |
| `./run --stop-services` | stops the services, keeping their data |
| `./run --help` | every command and option |

Some works read a public dataset that is not in the repository: `tools/fetch_dataset.py` downloads it into
`data/`, which Git ignores (see the [list of datasets](datasets.md)). Without the file, the work says how to
fetch it, and its tests leave out what needs the file, so `./run --all test` passes but checks less. To test
with every dataset, fetch them all once, before `./run --all test`. On Linux, macOS and Git Bash:

```sh
uv run tools/fetch_dataset.py $(uv run tools/fetch_dataset.py --list | cut -d' ' -f1)
```

On Windows PowerShell:

```powershell
uv run tools/fetch_dataset.py @(uv run tools/fetch_dataset.py --list | ForEach-Object { ($_ -split ' ')[0] })
```

`run` gives the program the input piped into it. On Linux, macOS and Git Bash:

```sh
echo "3233 17 2790" | ./run security/rsa run                     # prints 65
./run security/rsa run < security/rsa/tests/cases/textbook.in    # the same input, from a file: prints 65
```

On Windows PowerShell, which has no `<`, `Get-Content` pipes a file in:

```powershell
"3233 17 2790" | .\run.ps1 security/rsa run                                    # prints 65
Get-Content security\rsa\tests\cases\textbook.in | .\run.ps1 security/rsa run    # prints 65
```

Without a pipe, the program reads the keyboard. `run.ps1` gives the program each piped object as a line of
UTF-8 text ending in LF, the bytes `./run` gives on Linux and macOS, whatever the encoding of the console. It
starts the program once PowerShell has read all the piped input, so a program that answers line by line, or
input that is not text, needs `./run`.

`--no-color` (or `NO_COLOR=1`) gives plain output. With both engines installed, `CONTAINER_ENGINE=podman`
or `CONTAINER_ENGINE=docker` chooses one. The containers have no network unless the `work.toml` of the work
asks for it, and they see only the repository, mounted at `/work`, and the dependency cache of their image,
for the images that keep one.

A work that lists services in its `work.toml` (a database, the MQTT broker, the web server) starts them
before it runs; [containers/README.md](../containers/README.md#services) describes them. The web server
answers at <http://127.0.0.1:8080/> while it runs.

## 6. Running a work natively

The README of each work has a "Natively" section with the packages and the commands for Linux, macOS and
Windows, and says on which of them the commands were checked. They are the same commands the container runs,
from the `work.toml` of the work, so a passing native run gives the same result.

## 7. Clean-up

From the root of the repository, in this order:

```sh
./run --reset-services     # stop the services and delete their data volumes and network
./run --clean-images       # remove the images built here and the dependency caches
```

`--clean-images` removes the images that carry the label `io.github.ruanpato.computer-science-studies.toolchain`
and the volumes named `computer-science-studies-cache-<image>`, and nothing else.

The base images the builds start from and the images of the services were downloaded by digest, and may be
used by other projects too. To remove those as well, list them from the files of the repository:

```sh
grep -ho '[a-z0-9.-]*\.io/[^ ]*@sha256:[0-9a-f]*' compose.yaml containers/*/Containerfile | sort -u | xargs docker image rm
```

```powershell
Select-String -Path compose.yaml, containers\*\Containerfile -Pattern '[a-z0-9.-]+\.io/\S+@sha256:[0-9a-f]+' -AllMatches |
    ForEach-Object { $_.Matches.Value } | Sort-Object -Unique | ForEach-Object { docker image rm $_ }
```

An image that is not on the machine gives a "No such image" message, which can be ignored.

The build cache cannot be split by project. `docker builder prune` empties all of it, so other projects
build more slowly the next time but lose nothing; Podman keeps intermediate layers as unnamed images, which
`podman image prune` removes for every project. Skip this step if that matters to you.

Finally, delete the folder of the clone, which holds the `build/` folders of the works. With Podman, use
`podman` in place of `docker` in the commands above.

## 8. Known differences

### Docker and Podman

- Podman runs containers without root. `./run` adds `--userns=keep-id`, so the files a work writes in the
  repository belong to your user.
- On macOS and Windows, Podman runs in a machine that `podman machine start` must start after each reboot;
  Docker Desktop starts its own when it opens. `./run` says which one is not running.
- `podman compose` needs a compose provider installed. The services were tested with Docker Compose, called
  by Docker and by `podman compose`; `podman-compose` was not tried.
- With Docker Desktop running, `podman machine start` warns that it cannot take the Docker API pipe. The
  `podman` command works all the same, and `./run` uses it directly.

### Linux, macOS and Windows

- **Linux**: the images are built with your user and group ids (`USER_UID`, `USER_GID`), so what a work
  writes in `build/` belongs to you.
- **macOS and Windows**: the engine runs in a virtual machine, and the repository reaches it through a shared
  folder, which is slower than a Linux disk for builds with many small files. On Windows, a clone inside the
  WSL file system (for example under `~` in an Ubuntu distribution) is faster than one under `C:\`.
- **Windows**: `./run` works from Git Bash, and `run.ps1` from PowerShell; both build the same images and
  share them. PowerShell needs the execution policy of section 4.
- **Processors**: the images were built and tested on x86-64. On ARM machines, such as Macs with Apple
  silicon, they were not tried.

## 9. Dev container

An editor that supports dev containers, such as VS Code with the Dev Containers extension
(`ms-vscode-remote.remote-containers`), opens the repository in a container where `./run` works as on the
host. The repository has two configurations, and the editor asks which one to use:

| Configuration | File | Engine that `./run` uses | Where it works |
|---|---|---|---|
| Host engine | [`.devcontainer/devcontainer.json`](../.devcontainer/devcontainer.json) | the engine of the host, through its socket | Linux, macOS, and Windows with the clone inside WSL |
| Engine inside | [`.devcontainer/docker-in-docker/devcontainer.json`](../.devcontainer/docker-in-docker/devcontainer.json) | a Docker engine that runs inside the dev container | Linux, macOS and Windows, from any folder, `C:\` included |

Both are built from the `python` image of [containers/](../containers/README.md), so Python, `uv` and `ruff`
are there for the scripts of `tools/`. On top of it, two official features add the Docker CLI 29.9.3, from
the Docker apt repository, its Compose plugin (5.8.1 when this guide was checked), and Git:
`docker-outside-of-docker` 1.10.3 or `docker-in-docker` 4.1.3, and `git` 1.3.8. The container starts as root,
where the features set up the access to the engine, and the editor and the terminal run as the user `dev` of
the image. The extension that the features would install, `ms-azuretools.vscode-containers`, is turned off,
so the dev container installs no editor extension.

### Host engine

`./run` hands the engine the path of the repository, and the engine looks that path up on the host. So this
configuration mounts the repository at the same path as on the host, and mounts the socket of the engine,
`/var/run/docker.sock`, at `/var/run/docker-host.sock`. The user `dev` reaches that socket directly:
`DOCKER_HOST` points to it, and `dev` belongs to the group of the socket, root (0) on Docker Desktop and
`docker` on Linux. The feature also offers the socket at `/var/run/docker.sock` through a `socat` proxy, which
drops the output of a `docker run` that lasts more than half a second
([devcontainers/features#483](https://github.com/devcontainers/features/issues/483)); `./run` does not use it.

The images, the dependency caches and the services are the ones of the host: a work tested inside the dev
container does not build its image again outside it, and the reverse. The services keep the project name of
`compose.yaml`, so a work with services started from the dev container uses the same containers as one started
from the host.

- **Linux**: the dev container gives the user `dev` the ids of your user, so the images that `./run` builds
  from inside are the same as the ones it builds from the host.
- **macOS**: the engine has to see the folder of the clone at the same path as the Mac, as Docker Desktop
  does for the folders it shares with its virtual machine, `/Users` among them.
- **Windows**: a path such as `C:\...` is not a path inside a Linux container, so a clone under `C:\`
  does not start in this configuration. Clone the repository inside a WSL distribution, open it from there
  (in VS Code, with the WSL extension, `ms-vscode-remote.remote-wsl`) and reopen it in the container; or use
  the engine inside.

### Engine inside

The dev container runs its own Docker engine, in privileged mode, and `./run` builds the images there. They
are built again the first time, which needs the network to download the base images, and they stay in two
volumes of the host engine, `dind-var-lib-docker-<id>` and `dind-var-lib-containerd-<id>`, after the dev
container is removed. `docker volume ls --filter name=dind-var-lib-` lists them and `docker volume rm`
removes them. The images built inside take the same disk space as the ones of the host (section 1).

### With the dev container CLI

Without an editor, the dev container CLI (`@devcontainers/cli`, from npm) starts the same containers. It
needs Node.js:

```sh
npx @devcontainers/cli@0.91.0 up --workspace-folder .
npx @devcontainers/cli@0.91.0 exec --workspace-folder . ./run --list
npx @devcontainers/cli@0.91.0 exec --workspace-folder . ./run self-study/iterative-fibonacci test
```

For the engine inside, add `--config .devcontainer/docker-in-docker/devcontainer.json` to each command.

### Podman

VS Code uses Podman when its setting **Docker Path** (`dev.containers.dockerPath`) is `podman`, and the CLI
when it gets `--docker-path podman`. Inside, `./run` still calls `docker`:

- With the host engine, the feature mounts `/var/run/docker.sock` of the machine that runs the engine. With
  Podman, that path has to be a socket of the Docker API served by Podman, through `podman system service`
  or its `podman.socket` unit (<https://docs.podman.io/en/latest/markdown/podman-system-service.1.html>).
  `./run` then sees Docker, not Podman, and does not add `--userns=keep-id`.
- The engine inside needs a privileged container, and its feature was tested by its authors with Docker
  only.

### Editor extensions

None is required, and the dev container installs none. These help with the languages of the repository:

| Language or file | Extension |
|---|---|
| C and C++ | `ms-vscode.cpptools` (C/C++) or `llvm-vs-code-extensions.vscode-clangd` (clangd) |
| Python | `ms-python.python` (Python), `charliermarsh.ruff` (Ruff) |
| Java | `redhat.java` (Language Support for Java by Red Hat), or the pack `vscjava.vscode-java-pack` |
| Go | `golang.go` (Go) |
| Rust | `rust-lang.rust-analyzer` (rust-analyzer) |
| Haskell | `haskell.haskell` (Haskell) |
| JavaScript and TypeScript | `dbaeumer.vscode-eslint` (ESLint), `esbenp.prettier-vscode` (Prettier) |
| PHP | `bmewburn.vscode-intelephense-client` (PHP Intelephense) |
| R | `REditorSupport.r` (R) |
| Pascal | `alefragnani.pascal` (Pascal) |
| Fortran | `fortran-lang.linter-gfortran` (Modern Fortran) |
| VHDL | `hbohlin.vhdl-ls` (VHDL LS) |
| RISC-V assembly | `zhwu95.riscv` (RISC-V Support) |
| MIPS assembly | `kdarkhan.mips` (MIPS Support) |
| `work.toml` and other TOML files | `tamasfe.even-better-toml` (Even Better TOML) |
| Mermaid diagrams in Markdown | `bierner.markdown-mermaid` (Markdown Preview Mermaid Support) |
| `.editorconfig` | `EditorConfig.EditorConfig` (EditorConfig) |

The dev container has the tools of the `python` image only. The compilers and language servers of the other
toolchains are in their own images, where `./run` runs them, so an extension that needs one of them inside
the dev container gives syntax highlighting but finds no compiler to call.

### What was checked, and the limits

- On Windows 11, with Docker Desktop 29.9.3 and the dev container CLI 0.91.0, from a clone under `C:\`:
  - **engine inside**: `up` built the dev container, and inside it `./run --list` listed the works,
    `./run self-study/iterative-fibonacci test` passed, and `echo "3233 17 2790" | ./run security/rsa run`
    printed 65;
  - **host engine**: `up` stops with `invalid mount path: 'C:/Users/...' mount path must be absolute`, as
    described above. The same configuration with the repository mounted at
    `/run/desktop/mnt/host/c/Users/...`, the path at which the engine of Docker Desktop sees the folder, ran
    `./run --list`, the tests of `self-study/iterative-fibonacci` and `competitive-programming/uri-online-judge/c`
    and the RSA run above.
- Not tried: Linux, macOS, a clone inside WSL, Podman, the services from either dev container, and an editor
  (VS Code) opening the configurations.
- The host engine on Docker Desktop gives `dev` the root group (0) of the dev container, which lets it write
  the files of that group there. Access to the engine already gives root on the machine of the engine.
- The engine inside runs in a privileged container.

## 10. The site of GitHub Pages

The works that run in a browser also form a static site, which [`pages/`](../pages/README.md) builds on this machine
and publishes from the branch `gh-pages`:

```sh
sh pages/build.sh                                  # build the six works and put the site in pages/build/site
docker compose --profile web up --detach --wait    # look at it at http://127.0.0.1:8080/pages/build/site/
sh pages/publish.sh                                # commit it to the local branch gh-pages; nothing is pushed
git push origin gh-pages                           # publish it
```

`publish.sh` needs a clean working tree. On Windows, run the two scripts from Git Bash.
