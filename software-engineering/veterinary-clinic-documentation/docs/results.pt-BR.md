[English](results.md) · **Português**

# Resultados

Os casos de teste de [test-cases.pt-BR.md](test-cases.pt-BR.md) como rodaram no sistema, no container dele,
pelos passos que estão escritos lá. O executor grava este arquivo; não o edite.

- Data da execução: 2026-12-04.
- Versão do código: commit `0e84da08`, resumo `113f93491a793e5f`.
- Resultado: 16 de 32 casos passam, e 16 falham.

Um caso que falha mostra um requisito que o sistema não atende. A execução para na primeira conferência de um caso que
não é verdade, e a última coluna diz qual foi e o que havia no lugar.

| Caso | Resultado | O que aconteceu |
|---|---|---|
| [TC-01](test-cases.pt-BR.md#tc-01-um-visitante-se-cadastra) Um visitante se cadastra | passa | |
| [TC-02](test-cases.pt-BR.md#tc-02-um-cpf-que-não-é-válido-é-recusado) Um CPF que não é válido é recusado | passa | |
| [TC-03](test-cases.pt-BR.md#tc-03-um-cpf-com-espaços-e-um-sinal-é-guardado-só-com-os-dígitos) Um CPF com espaços e um sinal é guardado só com os dígitos | passa | |
| [TC-04](test-cases.pt-BR.md#tc-04-um-cpf-e-um-e-mail-já-usados-são-recusados) Um CPF e um e-mail já usados são recusados | passa | |
| [TC-05](test-cases.pt-BR.md#tc-05-duas-senhas-diferentes-são-recusadas) Duas senhas diferentes são recusadas | passa | |
| [TC-06](test-cases.pt-BR.md#tc-06-um-formulário-recusado-guarda-o-que-foi-digitado) Um formulário recusado guarda o que foi digitado | passa | |
| [TC-07](test-cases.pt-BR.md#tc-07-um-formulário-recusado-volta-sem-as-senhas) Um formulário recusado volta sem as senhas | **falha** | esperado: O campo "Senha" está vazio. Visto: `sardinha`. |
| [TC-08](test-cases.pt-BR.md#tc-08-um-funcionário-entra) Um funcionário entra | passa | |
| [TC-09](test-cases.pt-BR.md#tc-09-uma-senha-errada-e-um-e-mail-desconhecido-são-recusados) Uma senha errada e um e-mail desconhecido são recusados | passa | |
| [TC-10](test-cases.pt-BR.md#tc-10-um-cliente-entra) Um cliente entra | **falha** | esperado: Abre a página `schedule.php`. Visto: `login.php`, "Entrar". |
| [TC-11](test-cases.pt-BR.md#tc-11-o-que-se-digita-nunca-é-um-comando-do-banco) O que se digita nunca é um comando do banco | passa | |
| [TC-12](test-cases.pt-BR.md#tc-12-a-sessão-ganha-outro-identificador-no-login) A sessão ganha outro identificador no login | **falha** | esperado: O valor do cookie `PHPSESSID` é outro. |
| [TC-13](test-cases.pt-BR.md#tc-13-as-contagens-de-um-funcionário) As contagens de um funcionário | passa | |
| [TC-14](test-cases.pt-BR.md#tc-14-a-lista-de-um-funcionário) A lista de um funcionário | passa | |
| [TC-15](test-cases.pt-BR.md#tc-15-um-agendamento-do-banco-está-na-lista) Um agendamento do banco está na lista | passa | |
| [TC-16](test-cases.pt-BR.md#tc-16-um-cliente-agenda-uma-consulta) Um cliente agenda uma consulta | **falha** | esperado: Abre a página `schedule.php`. Visto: `schedule.php`, "404 Not Found", HTTP 404. |
| [TC-17](test-cases.pt-BR.md#tc-17-um-agendamento-precisa-de-um-animal-um-cliente-e-um-funcionário-que-existem) Um agendamento precisa de um animal, um cliente e um funcionário que existem | passa | |
| [TC-18](test-cases.pt-BR.md#tc-18-o-número-de-um-agendamento-abre-o-relatório-dele) O número de um agendamento abre o relatório dele | **falha** | esperado: Abre a página `report.php`, com o título "Atendimento". Visto: `appointments.php`, "Agendamentos". |
| [TC-19](test-cases.pt-BR.md#tc-19-o-relatório-de-um-agendamento) O relatório de um agendamento | passa | |
| [TC-20](test-cases.pt-BR.md#tc-20-um-agendamento-sem-relatório) Um agendamento sem relatório | **falha** | esperado: A página não mostra "Warning". Visto: "...Warning: Trying to access array offset on null in /var/www/h...". |
| [TC-21](test-cases.pt-BR.md#tc-21-um-funcionário-escreve-um-relatório) Um funcionário escreve um relatório | **falha** | esperado: O banco responde `1`. Visto: `0`. |
| [TC-22](test-cases.pt-BR.md#tc-22-um-agendamento-tem-um-relatório) Um agendamento tem um relatório | **falha** | esperado: O banco recusa. |
| [TC-23](test-cases.pt-BR.md#tc-23-o-menu-leva-aos-relatórios-e-ao-perfil) O menu leva aos relatórios e ao perfil | **falha** | esperado: Abre a página `reports.php`. Visto: `reports.php`, "404 Not Found", HTTP 404. |
| [TC-24](test-cases.pt-BR.md#tc-24-o-item-sair-do-menu-encerra-a-sessão) O item "Sair" do menu encerra a sessão | **falha** | esperado: Abre a página `login.php`, com o título "Entrar". Visto: `appointments.php`, "Agendamentos". |
| [TC-25](test-cases.pt-BR.md#tc-25-o-endereço-de-saída-encerra-a-sessão) O endereço de saída encerra a sessão | passa | |
| [TC-26](test-cases.pt-BR.md#tc-26-sem-login-não-há-agendamentos-nem-relatórios) Sem login não há agendamentos nem relatórios | passa | |
| [TC-27](test-cases.pt-BR.md#tc-27-um-cliente-não-abre-as-páginas-dos-funcionários) Um cliente não abre as páginas dos funcionários | **falha** | esperado: A página não mostra "Consultas em aberto". Visto: "...Consultas em aberto: 0 Consultas fechadas: 0 Id Data Horário...". |
| [TC-28](test-cases.pt-BR.md#tc-28-um-funcionário-não-abre-o-relatório-de-outro) Um funcionário não abre o relatório de outro | **falha** | esperado: A página não mostra "Pipoca". Visto: "...Pipoca Dono: Clotilde Pé-de-Moleque Espécie: hamster Raça: s...". |
| [TC-29](test-cases.pt-BR.md#tc-29-um-texto-do-banco-é-mostrado-como-texto) Um texto do banco é mostrado como texto | **falha** | esperado: A coluna "Dono" da tabela mostra `Gertrudes <i>Ronrom</i>, Clotilde Pé-de-Moleque, Gumercinda Novelo`. Visto: `Gertrudes Ronrom, Clotilde Pé-de-Moleque, Gumercinda Novelo`. |
| [TC-30](test-cases.pt-BR.md#tc-30-as-páginas-declaram-o-idioma-do-seu-texto) As páginas declaram o idioma do seu texto | **falha** | esperado: A página declara o idioma `pt-BR`. Visto: `br`. |
| [TC-31](test-cases.pt-BR.md#tc-31-as-imagens-das-páginas-carregam) As imagens das páginas carregam | **falha** | esperado: Toda imagem da página carrega. Visto: `cat_logo.png`. |
| [TC-32](test-cases.pt-BR.md#tc-32-os-campos-estão-ligados-aos-seus-rótulos) Os campos estão ligados aos seus rótulos | **falha** | esperado: Todo campo está ligado ao seu rótulo. Visto: `input-email`, `input-password`. |
