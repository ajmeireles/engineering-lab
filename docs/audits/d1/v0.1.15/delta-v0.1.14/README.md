# D1 v0.1.14 — delta N01 (candidato inativo)

Data: 13/12/2026. Projeto: ajmeireles/engineering-lab.
Predecessor oficial: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7671745911
Base exata: 0c5fd63f581626459c5020cc6ed59a7baed08378, docs/audits/d1/v0.1.13/.
Estado: DRAFT LOCAL — revisão estática; não autorizado para execução nem publicação.

## Conteúdo e decisão

N01.patch é um delta aplicável à raiz da pasta do candidato v0.1.13. Não é um snapshot integral nem modifica o repositório. file-hashes.csv fixa os SHA-256 de entrada e saída dos quatro módulos, calculados sobre os bytes de origem obtidos em Base64. A publicação futura deve preservar os ficheiros originais e gerar novo manifesto completo.

O delta acrescenta quatro entradas de validação de dados declarados: validate_profile, validate_owned_cycle, validate_outer e validate_owned_lifecycle. Os nomes anteriores continuam protegidos por ENABLED=False. As novas entradas reutilizam os corpos existentes, incluindo os caminhos de erro, e a composição chama diretamente os validadores puros. Os caminhos acquire_held e capture_manager_window não são alterados; nenhum worker, supervisor de aquisição, pin ou deadline foi modificado. A chamada direta aos validadores não concede autoridade e não é autorização de importação/execução. O resultado estrutural positivo continua BLOCKED. Os indicadores de autoridade e verificação continuam False por omissão; declarações sintéticas não são observações.

A compatibilidade preservada refere-se ao estado inativo existente. Não se afirma equivalência comportamental de combinações hipotéticas de interruptores ativados. A importação dos módulos ainda traz dependências de aquisição, incluindo o parser puro no worker procfs; a inspeção estática dos caminhos selecionados não constitui prova de isolamento integral da importação. Qualificação futura deve confirmar ausência de acesso nativo/subprocessos e ausência de efeitos inesperados. Não executar objetos Python arbitrários como dados não confiáveis; fixtures devem conter tipos concretos e bytes controlados.

## Inspeção estática efetuada

- Quatro ficheiros de origem recuperados no commit exato, em Base64, e SHA-256 correspondentes ao manifesto verificado.
- Sete substituições de texto inequívocas aplicadas aos dados; SHA-256 dos quatro resultados calculados. Todas as quatro atribuições ENABLED=False preservadas; nenhuma nova atribuição True.
- Comparação textual confirmou acquire_held e capture_manager_window byte-idênticos; os restantes módulos não são alvo do patch.
- Leitura dirigida das funções de validação e dependências usadas (parsers, recibos, correlações e inspeção de amostra), sem identificar chamadas diretas de aquisição nos caminhos puros selecionados; sem análise formal/exaustiva de todos os efeitos de importação ou exceções.
- O patch foi analisado por git apply --numstat / --stat, 4 ficheiros, 28 inserções, 4 eliminações. Não foi aplicado ao repositório, nem a um snapshot completo no container. Os hashes de saída derivam da transformação exata em memória dos bytes de origem, não de uma compilação ou teste.
- Nenhum módulo candidato importado, executado ou compilado. Nenhum teste comportamental. Nenhum resultado de fixture observado. N01: remediation proposed / awaiting independent review and qualification.

## QP-01B

Ver QP-01B-fixture-spec.csv. São especificações determinísticas propostas, não fixtures executáveis ou resultados. A autorização explícita de importação e execução e a conclusão de QP-01A continuam pré-requisitos. Os casos positivos devem ser construídos com dados sintéticos exclusivamente, respeitando os contratos existentes, e não reutilizar evidências nativas como prova de autoridade. Sem alterar ENABLED, monkeypatch de autoridade, kernel, subprocessos, acesso a fontes reais, rede ou retries. Se o isolamento da execução pura não puder ser demonstrado, BLOCKED.

## Gates e próximos passos

F01–F08 OPEN; N01 remediação candidata, N02 e N04 pendentes antes de D; N03 em E; N05 em D. B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS; I/H/IS, QG, BR, R, IC-R e T16 preservados. QP-01A INCOMPLETE (manifesto verificado pelo coordenador, não pelo auditor, interfaces e falhas por concluir). QP-01B–I não autorizadas. 12/22 oficial, 10/11 funcional indicativo não reavaliados. Financial Master e Coordinator suspensos conforme checkpoint. Custo adicional iniciado: zero.

Próximo: completar revisão estática focada nos interfaces e caminhos de falha afetados, materializar o delta e novo manifesto integral antes de publicação controlada expressamente autorizada; revisão independente incremental do candidato exato. Não executar QP-01B por implicação.
