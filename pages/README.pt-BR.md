[English](README.md) · **Português**

# O site do GitHub Pages

Os trabalhos do repositório que rodam no navegador, juntos num site estático para o GitHub Pages: a parada de ônibus
em three.js, o visualizador de autômatos finitos, a calculadora binomial, a página com controles deslizantes das
máquinas de vetores de suporte, a página do teorema central do limite e seis sequências dos desenhos de algoritmos de
grafos, sob uma página inicial em inglês e em português. O `build.sh` monta o site nesta máquina com o `./run`, o
`site.js` confere o site e o `publish.sh` faz um commit dele na branch `gh-pages`, que o GitHub Pages serve.

| | |
|---|---|
| Área | Base do repositório e infraestrutura |
| Linguagem e ferramentas | JavaScript no Node.js, shell POSIX, Git |
| Roda em | `node`; o `build.sh` e o `publish.sh` rodam no host e chamam o `./run` |

## O que pede

Um site que mostre as páginas dos trabalhos sem mudá-las, e em que uma conferência sem rede possa confiar.

- Cada página é o arquivo que o seu trabalho gera, copiado como está, no caminho que o trabalho tem no repositório.
- A parada de ônibus carrega o three.js 0.187.0, a versão do seu `package-lock.json`, do jsDelivr, e o seu mapa de
  importação guarda o hash de cada arquivo, tirado da cópia que o `copy-three.sh` faz a partir do npm.
- A conferência acha no site cada arquivo que uma página liga ou carrega, e nenhum arquivo de outro site além dos do
  three.js, cada um com o seu hash.
- Publicar é um commit na branch local `gh-pages`; enviá-la é um passo à parte.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
sh pages/build.sh                # gera os seis trabalhos, monta o site em pages/build/site e confere
./run pages test                 # o formato, o lint, a marcação e os testes da conferência
./run pages run check            # confere o site de novo
sh pages/publish.sh              # faz o commit do site na branch local gh-pages; nada é enviado
git push origin gh-pages         # publica
```

Para ver o site antes de publicar, suba o serviço `web` e abra <http://127.0.0.1:8080/pages/build/site/>:

```sh
docker compose --profile web up --detach --wait
./run --stop-services            # para o serviço depois
```

O `publish.sh` precisa da árvore de trabalho limpa, para que o site corresponda a um commit: a mensagem do commit na
`gh-pages` diz qual é. Na primeira vez, ele começa a `gh-pages` como uma branch sem histórico. O GitHub serve a branch
quando as configurações de Pages do repositório escolhem "Deploy from a branch", `gh-pages` e `/ (root)`.

### Nativo

O `build.sh` e o `publish.sh` já rodam no host, com um shell POSIX e o Git; os trabalhos rodam sempre nas suas
imagens. O `site.js` usa só os módulos do Node.js: `node pages/site.js check pages/build/site`. Ele rodou com o
Node.js 26.13, a versão da imagem `node`; outras versões não foram testadas.

### Exemplo

```text
$ sh pages/build.sh
the bus stop, whose copy of three.js gives the hashes... ok
the finite automata visualiser... ok
the binomial calculator... ok
the page of the support vector machines... ok
the page of the central limit theorem... ok
the six sequences of the drawings of graph algorithms... ok
The site is in pages/build/site.
24 files checked: every link and every file that a page loads is in the site, and only three.js comes from jsDelivr, with a hash.

To look at it: docker compose --profile web up --detach --wait, and then open
http://127.0.0.1:8080/pages/build/site/
```

## Conceitos

- **Um site de projeto.** O GitHub Pages serve a branch de um repositório num caminho com o nome do repositório, sob
  o endereço da conta. Todos os links do site são relativos, então ele funciona nesse caminho e sob o serviço `web`
  do mesmo jeito. O arquivo `.nojekyll` diz ao GitHub Pages para não rodar o Jekyll nos arquivos.
- **Um mapa de importação com hashes.** A parada de ônibus importa `three` e `three/addons/...` pelo nome; o seu mapa
  de importação transforma cada nome num endereço do jsDelivr, e a sua chave `integrity` dá o SHA-384 de cada
  arquivo, no formato do Subresource Integrity. Um navegador que conhece essa chave recusa um arquivo com outro hash.
- **Uma conferência sem rede.** O `site.js check` lê cada página e cada script do site: o `src` e o `href` de cada
  elemento, o mapa de importação e o `import` de cada script. Um endereço relativo tem que achar o seu arquivo (uma
  pasta quer dizer o seu `index.html`), um link pode ir para outro site, e o que mais vier de outro site tem que ser
  um arquivo do three.js no jsDelivr com o seu hash.

## Testes

O `./run pages test` confere os fontes com o prettier, o eslint, o html-validate e o csstree-validator, e roda o
`tests/site.test.js`: o endereço no jsDelivr de cada arquivo do three.js, o mapa de importação que a parada de ônibus
recebe, um site pequeno que passa na conferência, um site quebrado para cada tipo de problema que a conferência aponta
(uma página que falta, um script de outro site, um módulo que falta, um mapa de importação para outro endereço, um
módulo sem hash, uma página a que nada liga e um `.nojekyll` que falta), e as duas páginas iniciais, que têm que ligar
as mesmas páginas na mesma ordem. Uma verificação que falha mostra o que o seu comando imprimiu; o `node --test`
diz qual teste falhou.

## Limitações

- A parada de ônibus precisa do jsDelivr: quando o jsDelivr não responde, ou um arquivo não tem mais o seu hash, a
  cena não carrega, e a página avisa. Em 5 de dezembro de 2026 os cinco arquivos do three.js 0.187.0 no jsDelivr eram,
  byte a byte, a cópia que o `copy-three.sh` faz.
- Um navegador que não conhece a chave `integrity` dos mapas de importação carrega os arquivos do three.js sem
  conferi-los.
- A conferência não roda as páginas; ela só olha os endereços. As páginas foram vistas num navegador, baseado no
  Chromium, na largura de um computador.
- As páginas dos desenhos de algoritmos de grafos não têm um link de volta para a página inicial.
- O GitHub não monta o site: cada publicação é montada nesta máquina, e a `gh-pages` guarda um commit para cada uma.
