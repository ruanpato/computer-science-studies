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
and Git installed.

## 1. What you need

- **Git**, to get the code.
- **A container engine**: Docker (Docker Engine on Linux, Docker Desktop on macOS and Windows) or Podman.
  The services of the database and web works also need Compose: the Compose plugin of Docker, or
  `podman compose` with a provider installed.
- **Disk space**: only the images of the works you run are built. All of them together, with the service
  images, take about 16 GB; the largest is `haskell`, at 5.2 GB. [containers/README.md](../containers/README.md)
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
| `./run --stop-services` | stops the services, keeping their data |
| `./run --help` | every command and option |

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
