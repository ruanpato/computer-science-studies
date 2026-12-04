[English](traceability.md) · **Português**

# Rastreabilidade

De cada requisito para os casos de uso que precisam dele, para os casos de teste que o conferem, e para o que a última
execução diz. É escrita a partir dos outros documentos por `node scripts/check.js --write`; não a edite. Um requisito é
atendido quando todos os seus casos passam.

| Requisito | Casos de uso | Casos de teste | Situação |
|---|---|---|---|
| [FR-01](requirements.pt-BR.md#fr-01-um-visitante-se-cadastra-como-cliente) Um visitante se cadastra como cliente | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-01](test-cases.pt-BR.md#tc-01-um-visitante-se-cadastra) | atendido |
| [FR-02](requirements.pt-BR.md#fr-02-um-cpf-que-não-é-válido-é-recusado) Um CPF que não é válido é recusado | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-02](test-cases.pt-BR.md#tc-02-um-cpf-que-não-é-válido-é-recusado) | atendido |
| [FR-03](requirements.pt-BR.md#fr-03-um-cpf-pode-ser-digitado-com-espaços-e-sinais) Um CPF pode ser digitado com espaços e sinais | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-03](test-cases.pt-BR.md#tc-03-um-cpf-com-espaços-e-um-sinal-é-guardado-só-com-os-dígitos) | atendido |
| [FR-04](requirements.pt-BR.md#fr-04-um-cpf-ou-um-e-mail-já-usado-é-recusado) Um CPF ou um e-mail já usado é recusado | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-04](test-cases.pt-BR.md#tc-04-um-cpf-e-um-e-mail-já-usados-são-recusados) | atendido |
| [FR-05](requirements.pt-BR.md#fr-05-a-senha-tem-de-ser-digitada-igual-duas-vezes) A senha tem de ser digitada igual duas vezes | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-05](test-cases.pt-BR.md#tc-05-duas-senhas-diferentes-são-recusadas) | atendido |
| [FR-06](requirements.pt-BR.md#fr-06-um-cadastro-recusado-guarda-o-que-foi-digitado) Um cadastro recusado guarda o que foi digitado | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-06](test-cases.pt-BR.md#tc-06-um-formulário-recusado-guarda-o-que-foi-digitado) | atendido |
| [FR-07](requirements.pt-BR.md#fr-07-um-funcionário-entra) Um funcionário entra | [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-08](test-cases.pt-BR.md#tc-08-um-funcionário-entra) | atendido |
| [FR-08](requirements.pt-BR.md#fr-08-um-login-com-dados-errados-é-recusado) Um login com dados errados é recusado | [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-09](test-cases.pt-BR.md#tc-09-uma-senha-errada-e-um-e-mail-desconhecido-são-recusados) | atendido |
| [FR-09](requirements.pt-BR.md#fr-09-um-cliente-entra) Um cliente entra | [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-10](test-cases.pt-BR.md#tc-10-um-cliente-entra) | **não atendido** |
| [FR-10](requirements.pt-BR.md#fr-10-um-funcionário-vê-quantos-agendamentos-estão-em-aberto-e-fechados) Um funcionário vê quantos agendamentos estão em aberto e fechados | [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos) | [TC-13](test-cases.pt-BR.md#tc-13-as-contagens-de-um-funcionário) | atendido |
| [FR-11](requirements.pt-BR.md#fr-11-um-funcionário-vê-a-lista-de-agendamentos) Um funcionário vê a lista de agendamentos | [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos) | [TC-14](test-cases.pt-BR.md#tc-14-a-lista-de-um-funcionário) | atendido |
| [FR-12](requirements.pt-BR.md#fr-12-a-lista-só-tem-os-agendamentos-do-funcionário-que-entrou) A lista só tem os agendamentos do funcionário que entrou | [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos) | [TC-14](test-cases.pt-BR.md#tc-14-a-lista-de-um-funcionário) | atendido |
| [FR-13](requirements.pt-BR.md#fr-13-o-número-de-um-agendamento-abre-o-relatório-dele) O número de um agendamento abre o relatório dele | [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) | [TC-18](test-cases.pt-BR.md#tc-18-o-número-de-um-agendamento-abre-o-relatório-dele) | **não atendido** |
| [FR-14](requirements.pt-BR.md#fr-14-um-cliente-agenda-uma-consulta) Um cliente agenda uma consulta | [UC-04](use-cases.pt-BR.md#uc-04-agendar-uma-consulta) | [TC-16](test-cases.pt-BR.md#tc-16-um-cliente-agenda-uma-consulta) | **não atendido** |
| [FR-15](requirements.pt-BR.md#fr-15-um-agendamento-guardado-é-visto-pelo-seu-funcionário) Um agendamento guardado é visto pelo seu funcionário | [UC-04](use-cases.pt-BR.md#uc-04-agendar-uma-consulta) | [TC-15](test-cases.pt-BR.md#tc-15-um-agendamento-do-banco-está-na-lista) | atendido |
| [FR-16](requirements.pt-BR.md#fr-16-um-agendamento-cita-um-animal-um-cliente-e-um-funcionário-que-existem) Um agendamento cita um animal, um cliente e um funcionário que existem | [UC-04](use-cases.pt-BR.md#uc-04-agendar-uma-consulta) | [TC-17](test-cases.pt-BR.md#tc-17-um-agendamento-precisa-de-um-animal-um-cliente-e-um-funcionário-que-existem) | atendido |
| [FR-17](requirements.pt-BR.md#fr-17-um-funcionário-lê-o-relatório-de-um-agendamento) Um funcionário lê o relatório de um agendamento | [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) | [TC-19](test-cases.pt-BR.md#tc-19-o-relatório-de-um-agendamento) | atendido |
| [FR-18](requirements.pt-BR.md#fr-18-um-agendamento-sem-relatório-abre-uma-página-sem-erros) Um agendamento sem relatório abre uma página sem erros | [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) | [TC-20](test-cases.pt-BR.md#tc-20-um-agendamento-sem-relatório) | **não atendido** |
| [FR-19](requirements.pt-BR.md#fr-19-um-funcionário-escreve-o-relatório-de-um-agendamento) Um funcionário escreve o relatório de um agendamento | [UC-07](use-cases.pt-BR.md#uc-07-escrever-um-relatório) | [TC-21](test-cases.pt-BR.md#tc-21-um-funcionário-escreve-um-relatório) | **não atendido** |
| [FR-20](requirements.pt-BR.md#fr-20-o-menu-leva-aos-relatórios-e-ao-perfil) O menu leva aos relatórios e ao perfil | [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos) | [TC-23](test-cases.pt-BR.md#tc-23-o-menu-leva-aos-relatórios-e-ao-perfil) | **não atendido** |
| [FR-21](requirements.pt-BR.md#fr-21-um-agendamento-tem-no-máximo-um-relatório) Um agendamento tem no máximo um relatório | [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório), [UC-07](use-cases.pt-BR.md#uc-07-escrever-um-relatório) | [TC-22](test-cases.pt-BR.md#tc-22-um-agendamento-tem-um-relatório) | **não atendido** |
| [FR-22](requirements.pt-BR.md#fr-22-sair-encerra-a-sessão) "Sair" encerra a sessão | [UC-06](use-cases.pt-BR.md#uc-06-sair) | [TC-24](test-cases.pt-BR.md#tc-24-o-item-sair-do-menu-encerra-a-sessão) | **não atendido** |
| [FR-23](requirements.pt-BR.md#fr-23-o-endereço-de-saída-encerra-a-sessão) O endereço de saída encerra a sessão | [UC-06](use-cases.pt-BR.md#uc-06-sair) | [TC-25](test-cases.pt-BR.md#tc-25-o-endereço-de-saída-encerra-a-sessão) | atendido |
| [FR-24](requirements.pt-BR.md#fr-24-as-páginas-dos-funcionários-pedem-um-login) As páginas dos funcionários pedem um login | [UC-06](use-cases.pt-BR.md#uc-06-sair), [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos), [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) | [TC-26](test-cases.pt-BR.md#tc-26-sem-login-não-há-agendamentos-nem-relatórios) | atendido |
| [NFR-01](requirements.pt-BR.md#nfr-01-o-banco-não-guarda-as-senhas) O banco não guarda as senhas | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-01](test-cases.pt-BR.md#tc-01-um-visitante-se-cadastra) | atendido |
| [NFR-02](requirements.pt-BR.md#nfr-02-o-que-se-digita-nunca-muda-uma-consulta-sql) O que se digita nunca muda uma consulta SQL | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se), [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-11](test-cases.pt-BR.md#tc-11-o-que-se-digita-nunca-é-um-comando-do-banco) | atendido |
| [NFR-03](requirements.pt-BR.md#nfr-03-o-que-está-guardado-é-mostrado-como-texto) O que está guardado é mostrado como texto | [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos), [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) | [TC-29](test-cases.pt-BR.md#tc-29-um-texto-do-banco-é-mostrado-como-texto) | **não atendido** |
| [NFR-04](requirements.pt-BR.md#nfr-04-só-funcionários-abrem-as-páginas-dos-funcionários) Só funcionários abrem as páginas dos funcionários | [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos), [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) | [TC-27](test-cases.pt-BR.md#tc-27-um-cliente-não-abre-as-páginas-dos-funcionários) | **não atendido** |
| [NFR-05](requirements.pt-BR.md#nfr-05-um-funcionário-só-lê-os-relatórios-dos-próprios-agendamentos) Um funcionário só lê os relatórios dos próprios agendamentos | [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) | [TC-28](test-cases.pt-BR.md#tc-28-um-funcionário-não-abre-o-relatório-de-outro) | **não atendido** |
| [NFR-06](requirements.pt-BR.md#nfr-06-o-login-troca-o-identificador-da-sessão) O login troca o identificador da sessão | [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-12](test-cases.pt-BR.md#tc-12-a-sessão-ganha-outro-identificador-no-login) | **não atendido** |
| [NFR-07](requirements.pt-BR.md#nfr-07-uma-senha-nunca-volta-para-a-página) Uma senha nunca volta para a página | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) | [TC-07](test-cases.pt-BR.md#tc-07-um-formulário-recusado-volta-sem-as-senhas) | **não atendido** |
| [NFR-08](requirements.pt-BR.md#nfr-08-as-páginas-declaram-o-idioma-do-seu-texto) As páginas declaram o idioma do seu texto | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se), [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-30](test-cases.pt-BR.md#tc-30-as-páginas-declaram-o-idioma-do-seu-texto) | **não atendido** |
| [NFR-09](requirements.pt-BR.md#nfr-09-toda-imagem-de-uma-página-carrega) Toda imagem de uma página carrega | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se), [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-31](test-cases.pt-BR.md#tc-31-as-imagens-das-páginas-carregam) | **não atendido** |
| [NFR-10](requirements.pt-BR.md#nfr-10-todo-campo-está-ligado-ao-seu-rótulo) Todo campo está ligado ao seu rótulo | [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se), [UC-02](use-cases.pt-BR.md#uc-02-entrar) | [TC-32](test-cases.pt-BR.md#tc-32-os-campos-estão-ligados-aos-seus-rótulos) | **não atendido** |

## A partir dos casos de uso

| Caso de uso | Requisitos | Atendidos |
|---|---|---|
| [UC-01](use-cases.pt-BR.md#uc-01-cadastrar-se) Cadastrar-se | FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, NFR-01, NFR-02, NFR-07, NFR-08, NFR-09, NFR-10 | 8 / 12 |
| [UC-02](use-cases.pt-BR.md#uc-02-entrar) Entrar | FR-07, FR-08, FR-09, NFR-02, NFR-06, NFR-08, NFR-09, NFR-10 | 3 / 8 |
| [UC-06](use-cases.pt-BR.md#uc-06-sair) Sair | FR-22, FR-23, FR-24 | 2 / 3 |
| [UC-03](use-cases.pt-BR.md#uc-03-ver-os-agendamentos) Ver os agendamentos | FR-10, FR-11, FR-12, FR-20, FR-24, NFR-03, NFR-04 | 4 / 7 |
| [UC-04](use-cases.pt-BR.md#uc-04-agendar-uma-consulta) Agendar uma consulta | FR-14, FR-15, FR-16 | 2 / 3 |
| [UC-05](use-cases.pt-BR.md#uc-05-ler-um-relatório) Ler um relatório | FR-13, FR-17, FR-18, FR-21, FR-24, NFR-03, NFR-04, NFR-05 | 2 / 8 |
| [UC-07](use-cases.pt-BR.md#uc-07-escrever-um-relatório) Escrever um relatório | FR-19, FR-21 | 0 / 2 |
