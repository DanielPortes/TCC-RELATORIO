# Orientações do repositório (texto do TCC)

Texto do TCC "Estudo comparativo de modelos para previsão horária de PM2,5" (UFJF, Bacharelado em Ciência da Computação), orientado pela professora Luciana Conceição Dias Campos. Este repositório (`DanielPortes/TCC-RELATORIO`) é **público** no GitHub: tudo o que entra em commit fica visível.

Situação em 06/12/2026:
- Defesa **online em 09/12/2026** (a data anterior, 02/12, foi adiada).
- Banca: Heder Soares Bernardino, Leonardo Goliatt da Fonseca e a orientadora; suplente, Jairo Francisco de Souza (como em `main.tex`).
- Depois das correções da rodada 6, a orientadora liberou o envio do texto à banca como versão final.

## Estrutura e comandos

**Arquivos:**
- `main.tex` monta o documento.
- `tex/capitulos/`: os capítulos (`cap_01_introducao.tex` a `cap_06_conclusao.tex`) e o apêndice (`ap_a_teste_historico.tex`).
- `tex/pretextuais/`: o resumo e o abstract (`resumo_abstract.tex`).
- `figuras/` guarda as figuras, e `referencias.bib`, a bibliografia.
- `scripts/gerar_*.py` gera parte das figuras.

**Tabelas geradas:**
- `tex/tabelas/` é gerado pelo código do protocolo (`scripts/thesis/analyze.py`, no repositório `../TCC-wsl`). Número ou rótulo de tabela se muda lá, não à mão.
- Os treinamentos (set. 2026) gravaram o commit `f4726ee`, que não está em nenhuma branch porque o histórico foi rebaseado depois; o mesmo código, com árvore idêntica, é o commit `5a6a23a` de `origin/master`.
- As tabelas atuais (27/11/2026) foram geradas pelo commit `7140109` da branch `revisao-luciana4` (2.000 reamostragens do bootstrap em todas as tabelas, comparação com o XGBoost, verificação com as estações vizinhas). Em 06/12/2026, `origin/master` foi avançado até esse commit, e o repositório do código ficou público, porque a conclusão aponta para ele. Para conferir o protocolo, leia `git show origin/master:<arquivo>`. Para rodar os scripts de figuras deste repositório, aponte `THESIS_CODE_DIR` para uma cópia desse commit.
- O checkout local de `master` do `TCC-wsl` está muitos commits atrás de `origin/master`, tem alterações não commitadas e **não tem** `scripts/thesis/`. Não conclua nada sobre o protocolo olhando só esse checkout.

**Comandos:**
- Compilar: `latexmk -pdf main.tex`. O workflow do GitHub compila com `latexmk -pdf -interaction=nonstopmode -halt-on-error`.
- Pacote LaTeX novo também entra em `.github/texlive-packages.txt`, senão o build do GitHub quebra.
- Release com PDF: `bash scripts/criar_release_pdf.sh`. Exige árvore limpa e o `gh`, e cria um release público. **Só rode quando o autor pedir.**

**Documentos antigos:**
- `GUIA_REESCRITA_TCC.md` é de antes das rodadas 4 e 5 e está **desatualizado**: usa "teste histórico" e "holdout" e trata os Caps. 3 e 4 como ainda não lidos. Onde ele conflitar com este arquivo, vale este arquivo.

## O que a orientadora já leu e onde estão as correções

| Rodada | Data | O que ela leu | Onde está |
|---|---|---|---|
| 1 a 4 | jun. a nov. 2026 | Resumo, Caps. 1 a 3 e Cap. 4 até a 4.2.1 | `revisoes-orientadora/CRITICAS_E_PREFERENCIAS_ORIENTADORA.md` (consolidado) e `revisoes-orientadora/luciana4_*` |
| 5 | 20 e 21/11/2026 | Resumo, Caps. 1 a 4 inteiros e Cap. 5 até a Seção 5.3 | Fora do repositório, em `../Revisoes-orientadora/luciana5/`: `Resumo das correções.md`, `Análise crítica ponto a ponto.md` e a transcrição |
| 6 | 06/12/2026 | Só o Cap. 4 (Seções 4.3 a 4.8), anotado à mão no PDF, sem áudio | Fora do repositório, em `../Revisoes-orientadora/luciana6/`. As anotações são tinta achatada, sem comentários de PDF: para achá-las, compare a renderização das páginas com o PDF da rodada 5 |

**Sobre essas fontes:**
- O consolidado das rodadas 1 a 4 diz que os Caps. 4 a 6 não foram lidos. Isso deixou de valer na rodada 5.
- Da Seção 5.4 em diante, o Cap. 6 e o apêndice ainda não foram lidos por ela. Na rodada 6 ela leu só o Cap. 4.
- Os Caps. 1 a 3 foram aprovados no conteúdo ("ficou muito legal"), com correções pontuais.
- O Cap. 4 é a prioridade: ela o chamou de "muito confuso" e de "filé-mignon do trabalho".

**Privacidade:** a pasta `luciana5` tem um arquivo `Luciana correção 5 - trecho pessoal.md`. Esse arquivo, ou qualquer parte dele, **nunca** entra neste repositório.

## Como ela lê (lições da rodada 5)

A maior parte do que ela criticou no Cap. 2 na rodada 5 era texto acrescentado **depois** de ela aprovar o capítulo (commits de 02/11 e 10/11/2026). Esses acréscimos tinham tom defensivo e eram dirigidos a um revisor técnico, não a ela. Os padrões de crítica, em ordem de frequência:

1. **Referente sem antecedente:** "que busca?", "que escolha?", "que caso base?", "ele quem?". Ela lê em ordem; nada pode aparecer com artigo definido antes de ser apresentado.
2. **Decisão sem porquê:** "por que 6 horas?", "por que 27?", "por que seis faixas?".
3. **Texto que defende em vez de explicar:** "isso não é um erro", "limitação deste estudo" no meio do método, "ao custo de possivelmente…". Procedimento padrão descrito como se fosse peculiar ("sempre é assim!").
4. **Falta de figura:** ela pensa visualmente. O Cap. 2 só foi aprovado depois que as figuras entraram.
5. **Um nome para duas coisas, ou dois nomes para uma.**
6. **Conteúdo no lugar errado:** o essencial no apêndice; tema do trabalho no Cap. 2.
7. **Afirmação técnica contestada:** às vezes ela erra, mas sempre porque o texto não definiu o termo ou não citou a fonte.
8. **Registro:** ela prefere o nome completo e formal ("imputação de dados", "busca de hiperparâmetros", "são obtidos").

## Regras de escrita

Quebrar qualquer uma é regressão.

1. **Definir antes de usar.** Termo, sigla e símbolo são explicados no primeiro uso, com a sigla depois da explicação. Nenhum "a busca" ou "o caso base" antes de dizer o que é.
2. **Referenciar só para trás.** Nada de "como será visto adiante". Se algo é usado antes, a explicação sobe.
3. **Um nome por conceito, completo, no texto inteiro:**
   - **Dados:** imputação de dados; valor imputado (nunca "preenchido"); vazamento de dados; conjunto de dados; variável exógena.
   - **Validação e busca:** busca de hiperparâmetros (nunca só "busca"); validação cruzada temporal (o procedimento de três partições, também chamado de validação por janela expansiva) × bloco de validação (o conjunto de 21/10/2019 a 27/05/2020).
   - **Testes:** teste preliminar (27/05 a 31/12/2020) e teste final (2021 a 2023).
   - **Avaliação e modelos:** métricas de avaliação (não há "métrica principal"); neurônio; regressão Ridge; Seq2Seq com atenção e Seq2Seq com atenção por faixas.
   - **Contagem dos modelos:** 4 famílias, 7 modelos treinados, 5 previsões ingênuas.
   - **Picos:** **hora de pico** é uma hora com PM2,5 ≥ 35 µg/m³; **episódio de pico** é uma sequência de horas de pico consecutivas. Não use "pico" sozinho quando houver ambiguidade.
   - **Variáveis futuras conhecidas:** as variáveis cujo valor em t+k já é determinado no instante de emissão t (calendário, termos periódicos e as variáveis do PM10 defasadas de pelo menos 24 h em relação ao instante previsto). Substitui "conhecidas de antemão", expressão que ela rejeitou duas vezes. Apresente sempre com um exemplo de calendário.
   - **Nomes curtos dos modelos**, sugeridos por ela: LSTM-D (LSTM direta) e LSTM-R (LSTM recursiva), apresentados como sigla do nome completo na primeira vez ("LSTM direta (LSTM-D)"). Nas tabelas geradas fica o nome completo.
4. **Exemplo numérico pequeno** logo depois de cada conceito ou regra nova, como no Cap. 2 aprovado: janela com L = 3 e H = 2, imputação com 12, 14, –, –, 20, boosting com idades.
5. **Texto, figura e fórmula andam juntos.**
   - A figura fica perto do texto que a chama, e o texto diz o que observar ("Observe que…").
   - No Cap. 2, use figuras da literatura, não próprias.
   - Figura que ela pediu é para fazer. Pedidos em aberto: as estratégias multi-horizonte, o codificador-decodificador, o bootstrap, uma figura por modelo (entrada → modelo → saída) e um fluxograma do caminho dos dados.
6. **Equações** em `equation`, com `\label` e `\ref`, seguidas de "onde …" explicando cada símbolo.
7. **Toda escolha tem porquê:** um dado do próprio trabalho, como a autocorrelação da Seção 4.5, ou uma referência. Se foi só uma escolha, diga que foi e por qual motivo.
8. **Explicar, não defender.** Ressalva e limitação vão para o Cap. 6, não para o meio do método. Procedimento padrão se descreve em uma frase, sem ênfase.
9. **Cada capítulo no seu papel.**
   - **Cap. 1:** problema, dificuldade, lacuna e o que o trabalho faz, sem metodologia.
   - **Cap. 2:** só os conceitos usados, sem falar do PM2,5 deste trabalho.
   - **Cap. 3:** literatura.
   - **Cap. 4:** o que foi feito.
   - **Cap. 5:** resultados.
   - **Cap. 6:** conclusões, limitações e trabalhos futuros, incluindo Transformers, multitask learning com estações de MG, transfer learning e reprodutibilidade, como ela pediu.
10. **Corpo × apêndice.** O que é decisão ou resultado do trabalho fica no corpo, como a tabela de hiperparâmetros testados e escolhidos e o erro por pico. O apêndice é só complemento: "aquilo não é complementar, aquilo é o seu trabalho".
11. **História do projeto só quando justifica uma decisão.** O caso em que ela é necessária: o período de 2020 foi consultado nos estudos preliminares, e por isso 2021–2023 foi reservado como teste final. Fora disso, o texto descreve o procedimento final.
12. **Nada falso ou polêmico:**
    - "XGBoost é para dados tabulares";
    - "acurácia" em regressão;
    - "estudo experimental" (use "comparativo");
    - "prova", "garante", "estado da arte";
    - "a última camada não aplica função de ativação" (ela usa a ativação linear).
13. **Onde ela contestou e o texto estava certo, mantenha o conteúdo e esclareça a redação; não troque por algo errado:**
    - "leem" não tem acento (Acordo Ortográfico de 1990);
    - o boosting soma as árvores;
    - as folhas guardam valores;
    - a janela deslizante é a Fig. 2.1;
    - validação e teste: escreva as duas funções. A validação avalia a generalização durante o desenvolvimento e orienta as escolhas; o teste compara modelos em dados que não influenciaram nenhuma escolha.
14. **Ganho só se afirma quando o intervalo de confiança exclui o zero.** Caso contrário, é empate estatístico. Números vêm das tabelas geradas.

**Lições da rodada 6** (só no Cap. 4), na mesma linha:
- Termo usado antes de definido: "semente", "nível". Defina no lugar em que aparece pela primeira vez.
- Escolha própria apresentada sem dizer que é própria: diga "é uma escolha deste trabalho" e, quando houver, cite quem faz algo parecido.
- Tabela onde uma figura explica melhor (a defasagem do PM10 virou figura).
- Equação do Cap. 2 só citada no Cap. 4: repita-a no Cap. 4, com o rótulo próprio, em vez de mandar o leitor voltar.

## Capítulos já aprovados

Nos Caps. 1 a 3, faça só as correções que ela marcou. Nada de reescrever, acrescentar parágrafo de justificativa ou "melhorar" trecho aprovado sem pedido do autor. Foi isso que gerou boa parte das críticas da rodada 5.

**Especificação do Cap. 1, dada por ela:**
- Ordem: problema do PM2,5 e saúde; dificuldade de prever; lacuna (modelos variados, sem consenso e sem comparativo); o que este trabalho faz, com a estação no fim. Pode dizer qual modelo foi melhor, sem métricas e sem valores.
- Sem seção de motivação e sem "pergunta de pesquisa".
- Objetivo geral: comparar diferentes modelos para a previsão horária de PM2,5 nas 24 horas seguintes. Os objetivos específicos são as etapas da metodologia.
- Tem de dar vontade de continuar lendo: narrativo, concreto, sem jargão.

## Clareza e tamanho

- É um TCC de graduação: direto e fácil de acompanhar. Frases curtas, uma ideia por parágrafo.
- Cada resultado é dito uma vez; não repita no fim da seção, na discussão e na conclusão.
- O PDF tem 125 páginas (06/12/2026). As figuras pedidas por ela podem entrar. Para não crescer, prefira cortar ressalvas e verificações redundantes do corpo a cortar exemplos e figuras.
- Não acrescente experimento, métrica ou seção sem o autor pedir.

## Estado dos resultados (teste final, 2021 a 2023)

- O XGBoost (MAE 2,767 µg/m³) e a regressão Ridge (2,794) têm os menores erros e empatam: o IC de 95% da diferença vai de −0,009 a 0,074.
- As cinco redes ficam entre 2,870 e 2,979, todas piores que o XGBoost (IC exclui o zero).
- A melhor previsão ingênua é a média móvel de 24 horas (3,072).
- Todos os modelos treinados subestimam os picos: a previsão fica abaixo do observado em 93% a 99% das horas com PM2,5 ≥ 35 µg/m³ (Tabela 5.3).
- Não afirme que a falta de meteorologia é o que limita a previsão. O teste com as estações vizinhas (Aeroporto e Córregos) e com a meteorologia do Aeroporto não reduziu o erro (Seção 5.5 e tabela no apêndice).

## Antes de entregar

- [ ] As regras de escrita foram conferidas no trecho alterado?
- [ ] Algum termo aparece com artigo definido antes de ser apresentado?
- [ ] Toda escolha nova tem o porquê?
- [ ] O PDF compila sem referência indefinida e sem linha passando da margem?
- [ ] As figuras e tabelas ficaram perto do texto que as chama? Confira no PDF, não no `.tex`.
- [ ] Os números citados batem com as tabelas geradas?

## Git

- Faça commit só quando o autor pedir.
- Commits curtos no imperativo, com escopo (`tex:`, `docs:`, `ci:`).
- Nunca cite ferramentas de IA em commits, branches, autoria ou PRs.
- Não entram no repositório: PDFs de release, a pasta `tmp/`, e conteúdo pessoal das reuniões (a transcrição só entra sem o trecho pessoal).
