# MLLM-INTEGRATED-SYNTH-01 — contrato de aceitação v0.1.3
13/12/2026 UTC | DELTA DOCUMENTAL LOCAL | BLOCKED FOR EXECUTION

## 1. Decisão e precedência
Autorização exclusiva do PO para remediação documental F01–F06. Nenhum script do projeto, agente, workflow ou operação no alvo executado. Sem publicação, instalação, custos adicionais, alteração de privilégios ou permissões. Coordinator e desenvolvimento suspensos. A v0.1.2 integral permanece anexo normativo, sem alteração. Em divergência bloquear e preservar o requisito mais restritivo. NoNewPrivileges=yes no supervisor, 1 vCPU, 256 MiB, 64 tarefas, swap zero, sem duplicação dos tetos; NNP=0 no bootstrap não autorizado. Nenhuma aceitação de risco ou dispensa.

## 2. Disposição conjunta dos findings
| Finding | Disposição | Estado |
|---|---|---|
| F01 | Registo individual I/H/IS abaixo | Remediação documental |
| F02 | Inventário de famílias e âncoras do K-R6; não equivale a auditoria exaustiva | Aberto |
| F03 | Separação de decisão documental, ensaio sintético e admissão definitiva | Remediação documental |
| F04 | Esquema de evidência e estados explícitos | Remediação documental |
| F05 | Registo de identificadores e precedência; definições históricas em falta não reconstruídas | Parcial |
| F06 | Reconciliação financeira e condição prévia de custo zero | Aberto, dependente de evidência da conta |

## 3. Registo individual de aceitação (F01)
Transcrição dos critérios I/H da v0.1.2. Todos permanecem PENDENTES de aceitação integrada. Os critérios IS são índices complementares, sem substituir os critérios normativos. Cada registo requer evidência individual, ainda que uma mesma evidência possa ser referenciada por vários critérios.

| Gate | Evidência exigida (original) | Condição de bloqueio (original) | Estado |
|---|---|---|---|
| I01 | Identidade do runner, versões e hashes dos executáveis e bibliotecas relevantes; nenhuma aquisição nova; proveniência/correlação com fornecedor antes de admitir runtime | Versão, integridade ou autoridade desconhecida para o componente que se pretende executar | PENDENTE |
| I02 | Desenho explícito de bootstrap, supervisor e payload; fronteira de UID/GID e estado NNP de cada fase; helpers autorizados identificados | Necessidade de sudo, relaxamento de NNP do supervisor ou migração fora da subárvore própria não autorizada | PENDENTE |
| I03 | Na mesma VM, binding composto MLLM-CG-EVIDENCE-02, limites do pai e filho, identidade do processo sintético e mapas reais | Divergência, ausência de controlo ou corrida não resolvida | PENDENTE |
| I04 | Identidade subordinada do processo sintético, grupos/capacidades/NNP, ausência de descritores, credenciais e canais privilegiados não autorizados; tentativa negativa restrita a fixtures próprias | O payload pode alterar o supervisor, estado/runtime ou recursos fora da sua fronteira; prova incompleta mantém B03 bloqueado | PENDENTE |
| I05 | Evidência de membership e de limites aplicáveis; se necessário, ensaio de enforcement estritamente limitado, aprovado separadamente, sem carga de terceiros | Readback isolado apresentado como enforcement; violação dos tetos 1 vCPU, 256 MiB, 64 tarefas, swap 0 | PENDENTE |
| I06 | Terminação do processo e descendentes, remoção do filho, restauro de controladores, confirmação de recolha da unidade pelo gestor | Cleanup não confirmado; não reutilizar nem fazer retry automático | PENDENTE |
| I07 | Registo sanitizado de resultados e revalidação financeira; nenhum segredo, código privado, artefacto externo ou inferência | Qualquer custo adicional ou incapacidade de confirmar a condição financeira | PENDENTE |
| H01 | Identidade de fornecedor e medições I01 | Componente desconhecido ou alteração da baseline | PENDENTE |
| H02 | Bootstrap limitado, helpers exatos, saída e recolha confirmadas | NNP do supervisor alterado, unidade não recolhida, fase fora dos limites | PENDENTE |
| H03 | Uma referência nsfs, tipo/owner/inode e mapas vinculados | Referência não validada, race ou descritor extra | PENDENTE |
| H04 | NNP=yes no gestor e NNP=1 kernel, identidade composta do supervisor | Falha de binding, divergência ou ausência de controlo | PENDENTE |
| H05 | Filho com UID/GID subordinado real, membership e capacidades verificadas antes de release | Credenciais, descritores ou autoridade indevida; nenhum payload executado | PENDENTE |
| H06 | Restauro e recolha das unidades; todos os FDs conhecidos fechados | Limpeza incompleta ou estado desconhecido | PENDENTE |
| H07 | Evidência sanitizada e condição financeira confirmada | Custo adicional, ausência de confirmação ou logs indevidos | PENDENTE |

### Índices complementares
| Índice | Referência histórica | Estado original |
|---|---|---|
| IS10 | Revisão integral dos gates históricos, riscos e decisões; autorização específica | Pendente |
| IS01 | I01/H01; baseline; B02 | Parcial documental; supply chain e inventário histórico integral pendentes |
| IS02 | I02/H02; IC-R02 | Pendente; NNP=0 não autorizado |
| IS03 | I03/I04/H03/H05 | Pendente; referência, mapas, race |
| IS04 | I02/I04/H04/H05 | Pendente operacional; NNP obrigatório |
| IS05 | I03/I05/H04/H05 | Pendente; limites e membership |
| IS06 | I03/H03/H04 | Pendente na mesma VM |
| IS07 | I05 | Carga não autorizada |
| IS08 | I06/H02/H06 | Pendente; duas unidades e FDs |
| IS09 | I04/I07/H07; B03/B04 | Pendente; custo, rede, credenciais |
| IS10 | Todos I/H, T16/QG11/QG12, IC-R01–R04 | Revisão independente e autorizações pendentes |

## 4. Fases e decisões (F03)
- D0: documentação e integridade; esta autorização limita-se a D0. Não autoriza preparação executável nem publicação.
- D1: eventual ensaio sintético: decisão PO distinta, escopo explícito, identidade/proveniência e custo zero demonstrados antes de admissão; critérios de separação, binding, identidade, limites, contenção, recolha e registo mantidos. A configuração e membership não são enforcement. Nenhuma fase NNP=0, namespace, migração, carga ou alteração de privilégios está autorizada. Se os requisitos prévios não estiverem satisfeitos, bloquear a proposta em vez de dispensar gates.
- D2: admissão definitiva: exige evidência integrada completa I/H/IS, equivalência K-R6, enforcement quando autorizado separadamente, supply chain/licenciamento, isolamento e autoridade, cleanup, reconciliação financeira e todos os gates históricos. Nenhum PASS sintético autoriza agente real, autenticação ou inferência. B02/B03 permanecem bloqueados. Não se cria uma exceção para D1 relativamente a qualquer controlo necessário ao seu escopo.

## 5. Evidências normalizadas (F04)
Registo declarativo por gate: identificador; versão/hash do contrato; fonte normativa e localização; fase; autorização PO e escopo; referência de baseline e ambiente; data de referência/recolha; origem da evidência; tipo (documental, histórica, integrada); resultado observado; condição de aceitação; estado; limitações; referência ao artefacto/hash; responsável pela revisão; decisão PO quando aplicável. Não recolher segredos, paths privados ou stderr bruto. Estados: PENDENTE, BLOQUEADO, PARCIAL HISTÓRICO, DOCUMENTADO, PASS INTEGRADO (apenas evidência suficiente e decisão aplicável). Sem valores presumidos ou PASS por ausência de dados. Reutilizar referência em vez de repetir ensaio. Divergência ou ausência de evidência bloqueia promoção.

## 6. Inventário K-R6 (F02)
Fonte recuperada: MLLM-D3-15-K-R6-source.txt, SHA256 3e285023e69184e6af61f2b6c3c6166822f4593804a69e17a1f44e31dd2e87c8. Âncoras textuais verificadas: options L193–202 (read-only, UID/GID, capabilities, NNP, recursos, tmpfs); create L1160–1179 (criação e verificação); agente histórico L1369 (limites distintos, core dumps, logging, ambiente); audit_policy L236, setup_audit_policy L878, validate_setup_audit_snapshot L889, stable_dual L910; bounded_attempts L969; remove_all L1247. As 17 famílias da matriz v0.1.2 mantêm-se integralmente. Os limites históricos de 2 GiB do agente não são transferíveis ao sintético. Não se declara inventário exaustivo nem equivalência de todas as linhas; F02 permanece aberto. Nenhum controlo omitido deixa de ser obrigatório.

## 7. Governação e inventário (F05)
I01–I07, H01–H07, IS01–IS10, BR01–BR07, R01–R06, IC-R01–R04, T16/QG11/QG12, B02/B03/B04 e todos os demais gates históricos preservados. R01–R06 estão integralmente reproduzidos no anexo normativo. IC-R02 inerente crítico, residual indeterminado. B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS. Não presumir equivalência entre identificadores. As definições integrais de todos os gates históricos não foram recuperadas nesta sessão; F05 parcial, bloqueia promoção. Fontes oficiais herdadas: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663628690 e https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663572831 .

## 8. Bloqueios e decisão consolidada (F06)
| Bloqueio | Evidência ainda necessária | Natureza |
|---|---|---|
| BR01 | Referência nsfs validada no ambiente específico | Operacional |
| BR02 | Autoridade e identidade efetivas na mesma VM; limites de confiança documentados | Operacional + decisão de arquitetura |
| BR03 | Equivalência efetiva de todos os controlos K-R6 | Documental + operacional |
| BR04 | Proveniência, licenças e identidade dos binários efetivos | Documental + observação do alvo |
| BR05 | Membership e enforcement, distinguindo configuração de carga | Operacional, autorização distinta |
| BR06 | Recolha integral e restauro confirmados | Operacional |
| BR07 | Evidência de orçamento bloqueado, custo adicional zero e reconciliação da conta | Administrativa/financeira; não exige ensaio |

F06 permanece aberto: não há acesso comprovado ao estado financeiro nesta sessão. Não inferir custo efetivo zero de ausência de execução ou gratuitidade nominal. Não autorizar novo ensaio antes de confirmação da condição financeira e dos requisitos prévios aplicáveis. Próxima decisão PO: aceitar o delta como registo documental, sem aceitar riscos nem aprovar execução; resolver F02/F05 por recuperação dirigida de evidências existentes e F06 por comprovativo administrativo; só depois avaliar um escopo operacional específico. Não repetir revisões genéricas nem ensaios #24/#26. Progresso oficial 12/22 (54,5%), técnico indicativo 10/11 (90,9%); 125/125 e 36/36 históricos, não repetidos.

Parecer: DOCUMENTARY DELTA PREPARED — OPEN F02/F05/F06 — BLOCKED FOR EXECUTION.

## 9. Changelog
v0.1.3: critérios individualizados, fases, esquema de evidência, disposição conjunta e bloqueios classificados. Não promove gates. v0.1.2 integral segue, preservando bytes originais.

---
## Anexo normativo — v0.1.2 integral

# MLLM-INTEGRATED-SYNTH-01 — contrato de aceitação integrado v0.1.2
13/12/2026 UTC | DRAFT LOCAL DECLARATIVO | BLOCKED FOR EXECUTION

## 1. Escopo e precedência
Autorização PO: consolidação exclusivamente documental local. Sem publicação, execução do alvo, instalação, custos adicionais ou alteração de privilégios/permissões. Coordinator e desenvolvimento suspensos. A versão v0.1.1 é incorporada integralmente no anexo; os critérios históricos mantêm precedência e nenhuma dispensa é criada. NNP=yes no supervisor, 1 vCPU, 256 MiB, 64 tarefas, swap zero, sem duplicação simultânea dos tetos. NNP=0 no bootstrap permanece hipótese não autorizada. Nenhum ensaio repetido. Qualquer divergência, falta de evidência ou alteração de baseline bloqueia promoção.

## 2. Integridade e fontes
Manifesto v0.1.1 recalculado: 5/5 correspondências. K-R6 SHA256 3e285023e69184e6af61f2b6c3c6166822f4593804a69e17a1f44e31dd2e87c8, coincide com valor histórico D3.16-C recuperado na revisão anterior. Baseline oficial: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663628690 e https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663572831. Não se efetuou nova consulta externa nesta consolidação. Matriz abaixo consolida a matriz documental da resposta anterior; não constitui verificação de disponibilidade no alvo, auditoria exaustiva K-R6 ou certificação independente.

## 3. Equivalência K-R6 — candidatos, não configuração aprovada
| Família | Alternativa documental | Evidência necessária | Gate |
|---|---|---|---|
| NNP | NoNewPrivileges | Propriedade e estado kernel vinculados ao supervisor e filho | H04/H05 |
| CPU, RAM, swap, tarefas | CPUQuota, MemoryMax, MemorySwapMax, TasksMax | Limites efetivos, hierarquia e membership; #26 apenas filho vazio; enforcement separado | I03/I05 |
| UID/GID | User namespace | Identidade subordinada real e mapas na mesma VM; #24 parcial | H03/H05 |
| Capacidades | CapabilityBoundingSet e credenciais | Estado efetivo e ausência de autoridade residual | I04/H05 |
| Filesystem | ProtectSystem e mount namespace | Equivalência read-only e fronteiras de acesso | I04 |
| tmpfs | TemporaryFileSystem | Restrições equivalentes e limites agregados | I04/I05 |
| Dispositivos | PrivateDevices | Ausência de acesso não autorizado | I04 |
| Rede/DNS | PrivateNetwork | Ausência de acesso externo; nenhuma exceção histórica transferida | I04/I07 |
| Syscalls | SystemCallFilter/seccomp | Política e equivalência efetiva | I04 |
| Processos | Namespaces/cgroups | Identidade, membership e isolamento | I03/I04 |
| Credenciais | Ambiente restrito e isolamento de ficheiros | Ausência de credenciais/canais/FDs indevidos | I04/H05 |
| Timeouts/cancelamento | Ciclo de vida systemd | Terminação limitada e confirmação de descendentes | I06 |
| Cleanup | Recolha de unidades | Restauro, remoção, recolha e fecho de FDs; #26 parcial | I06/H06 |
| Auditoria | Contrato de evidências | Registo sanitizado e vinculado à baseline | I07/H07 |
| Financeiro | Quotas/faturação GitHub | Condição custo adicional zero e reconciliação | I07/H07/B04 |
| RPC/ACP | Controlos aplicacionais K-R6 | Preservação integral; admissão futura separada | IS10 |
| Proveniência | Inventário/hashes/supply chain | Binários efetivos e licenças | I01/H01/B02 |

Landlock e OCI rootless permanecem alternativas de contingência não qualificadas, sem adoção. Docker partilhado e VM sem contenção individual não admissíveis nesta via. Referências herdadas: https://www.freedesktop.org/software/systemd/man/255/systemd.exec.html ; https://www.freedesktop.org/software/systemd/man/255/systemd.resource-control.html ; https://www.freedesktop.org/software/systemd/man/255/systemd.kill.html ; https://docs.docker.com/engine/security/seccomp/ ; https://docs.github.com/en/actions/reference/security/secure-use .

## 4. Registo de aceitação por gate
Todos os gates abaixo permanecem pendentes de aceitação integrada; evidência histórica parcial não é PASS integrado.
| Gate | Evidência a anexar | Estado |
|---|---|---|
| I01/H01/IS01 | Identidade, versões, hashes, fornecedor, licenças | Pendente |
| I02/H02/IS02 | Separação de fases, limites agregados, autorização específica e término bootstrap | Desenho candidato |
| I03/H03/IS03/IS06 | Binding composto na mesma VM, referência nsfs, mapas e identidade | #24/#26 parciais em VMs distintas |
| H04/IS04 | NNP obrigatório no gestor/kernel e identidade vinculada | #26 parcial |
| I04/H05/IS04/IS09 | Identidade subordinada, capacidades, canais, credenciais e equivalência integral K-R6 | Pendente; B03 bloqueado |
| I05/IS05/IS07 | Membership, limites aplicáveis; enforcement com autorização distinta | #26 readback apenas; carga não autorizada |
| I06/H06/IS08 | Terminação, restauro, remoção e recolha integral | #26 filho removido; unidade não verificada |
| I07/H07/IS09 | Evidências sanitizadas e confirmação financeira | Pendente |
| IS10 | Revisão integral dos gates históricos, riscos e decisões; autorização específica | Pendente |

## 5. Bloqueios e decisão
BR01 transferência nsfs; BR02 autoridade exclusiva; BR03 equivalência Docker/runner; BR04 proveniência; BR05 enforcement; BR06 cleanup; BR07 financeiro. Identificadores complementares, sem substituir IC-R01–R04 ou R01–R06. B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS; T16/QG11/QG12 preservados. Sem aceitação de risco. Progresso oficial 12/22 (54,5%), técnico indicativo 10/11 (90,9%); 125/125 e 36/36 históricos não repetidos. A revisão independente integral e inventário exaustivo dos controlos K-R6 continuam pendentes. Próxima decisão proposta: revisão documental do contrato por revisor independente, sem execução ou publicação. Parecer: CONTRACT CONSOLIDATED — BLOCKED FOR EXECUTION.

## 6. Changelog
v0.1.2: acrescentada matriz consolidada, evidências por gate e estado de bloqueios; v0.1.1 integral preservada abaixo. Nenhum gate promovido.

---
## Anexo normativo — v0.1.1 integral

# MLLM-INTEGRATED-SYNTH-01 — v0.1.1-draft
13/12/2026 UTC | LOCAL DECLARATIVE DRAFT | BLOCKED FOR EXECUTION

Autorização PO: recuperação documental e correção local exclusiva. Não autoriza publicação, execução, alteração de privilégios ou permissões, instalação, despesa adicional, agentes ou inferência. Coordinator e desenvolvimento suspensos. Nenhum ensaio repetido. Esta revisão não constitui aprovação operacional nem aceitação de risco.

## Proveniência e precedência
Baseline oficial: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663628690 e https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663572831 (consultados na revisão anterior). Os dois documentos predecessores recuperados integralmente coincidem com os hashes desses registos. O código K-R6 foi recuperado como texto, sem executar; hash local calculado, sem comparação com manifesto oficial K-R6 nesta revisão. A v0.1.0 permanece imutável. Em conflito prevalece o limite mais restritivo e bloqueia-se a promoção; nenhum gate histórico é substituído. I01–I07 e H01–H07 são transcritos abaixo sem alteração. Os IS01–IS10 são apenas índices complementares, não novos critérios de dispensa.

## Delta de integração
O contrato detalhado A–F do desenho predecessor (reproduzido abaixo) prevalece sobre as simplificações do draft v0.1.0. NoNewPrivileges=yes obrigatório no supervisor desde criação; NNP=1 medido no kernel e herdado; nenhum relaxamento. NNP=0 no bootstrap é apenas hipótese de desenho, NÃO autorizada. Bootstrap e supervisor sequenciais, sem duplicação simultânea dos tetos; contabilização do orquestrador e limites agregados ainda requer prova. Um único FD nsfs validado constitui referência sensível, não prova ausência de autoridade; nenhum outro FD de controlo transferido. Handoff por socketpair/SCM_RIGHTS e systemd --pipe são candidatos não autorizados; sem presumir suporte do pacote downstream. Identidade subordinada real UID/GID 65534, grupos vazios, capabilities efetivas/permitted/inheritable/ambient e bounding set zeradas, NNP=1, fecho dos FDs antes de release; prova interna e externa necessária. Nenhuma migração, namespace, unidade, socket ou carga criada nesta revisão. Limites 100000/100000 CPU, 268435456 bytes, pids64, swap0; confirmar ancestrais, binding composto completo e cleanup das duas unidades. Sem retry automático. Sem release perante incerteza.

## Matriz complementar de correspondência (documental, não PASS operacional)
| Índice | Referências preservadas | Estado |
|---|---|---|
| IS01 | I01/H01; baseline; B02 | Parcial documental; supply chain e inventário histórico integral pendentes |
| IS02 | I02/H02; IC-R02 | Pendente; NNP=0 não autorizado |
| IS03 | I03/I04/H03/H05 | Pendente; referência, mapas, race |
| IS04 | I02/I04/H04/H05 | Pendente operacional; NNP obrigatório |
| IS05 | I03/I05/H04/H05 | Pendente; limites e membership |
| IS06 | I03/H03/H04 | Pendente na mesma VM |
| IS07 | I05 | Carga não autorizada |
| IS08 | I06/H02/H06 | Pendente; duas unidades e FDs |
| IS09 | I04/I07/H07; B03/B04 | Pendente; custo, rede, credenciais |
| IS10 | Todos I/H, T16/QG11/QG12, IC-R01–R04 | Revisão independente e autorizações pendentes |

## K-R6 — correspondência parcial por inspeção textual
Fonte MLLM-D3-15-K-R6-source.txt, linhas originais 194–202, 1160–1185, 1369–1388, 1391–1485; funções audit_policy, setup_audit_policy, validate_setup_audit_snapshot, stable_dual. Não se executou o código.
| Família observada | Requisito integrado / estado |
|---|---|
| Identidade e capacidades | UID/GID subordinado, cap-drop ALL, NNP, sem privileged; I02/I04/H05, pendente |
| Filesystem | root readonly; tmpfs restrito; sem mounts/binds/devices não autorizados; I04, equivalência pendente |
| Recursos | auxiliares 1 CPU/256MiB/64/swap0; agente histórico 2GiB, não aplicável ao sintético; I05 pendente |
| Rede | sem rede externa no sintético; não reutilizar exceções históricas de proxy, DNS local, pinning e auditoria como autorização de rede; I04/I07 pendentes |
| Credenciais e ambiente | ambiente allowlist, proxies vazios, sem credenciais, core dumps desativados, logs sanitizados; I04/I07 pendentes |
| Processos e protocolo | process guard, allowlist RPC/ACP e correlação; preservar para futura admissão, não executar autenticação, session/new ou inferência neste delta |
| Quotas | quota guards e comparação anterior/posterior históricos; não equivalem a prova financeira cloud; I07 pendente |
| Auditoria e cleanup | evidências estáveis, rejeição de divergências, limpeza restrita; I06/I07 pendentes |
| Seccomp e restantes controlos | requisito mantido; equivalência e inventário exaustivo não demonstrados; bloqueia promoção |

A inspeção dirigida não constitui auditoria integral das 177034 bytes nem prova de equivalência Docker→runner. Os controlos não enumerados continuam obrigatórios. Não se introduz configuração executável ou exceção.

## Riscos e governação
B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS; IC-R01–R04, T16/QG11/QG12 preservados; IC-R02 inerente crítico, residual indeterminado. Host/runner e mesmo UID continuam base de confiança não isolada. Os riscos R01–R06 do draft original são preservados abaixo, sem renumeração nem equivalência presumida com IC-R01–R04. Licenciamento, supply chain, custo real, autoridade exclusiva, seccomp, enforcement, cleanup e inventário integral de gates históricos pendentes. Progresso 12/22 oficial, 10/11 funcional indicativo, 125/125 histórico e 36/36 delta preservados sem repetição.

## Anexo A — plano predecessor integral (fonte normativa do desenho)
# MLLM — Plano de qualificação integrada da contenção v0.1.0

Data de referência: 2026-12-13 UTC. Estado: PROPOSTA; não autoriza execução, publicação, aceitação de risco ou alteração dos quality gates.

## Evidência preservada

- Main: d4d1960380982486c0a1272987e5efa15d345d97 (protegida; verificada novamente).
- Ensaio #23: inventário do runner; 15 nomes de variáveis pesquisados ausentes, não prova ausência de credenciais em outros canais.
- Ensaio #24: mapping PASS, delegação BLOCKED; ID 49049040834. O mapeamento foi confirmado naquele runner, não em todos os futuros runners.
- Ensaio #25: diagnóstico 8/9, marcador user.delegate não validado; ID 49049534050.
- MLLM-CG-EVIDENCE-02 aprovado exclusivamente para ensaio sintético.
- Ensaio #26: ID 49050513334, job 150878240984, tentativa 1, workflow_dispatch, commit 0339ac4217c67b2bb4e9611e519c06a22ca58816. Janela do run 01:20:06–01:20:14 UTC; log do resultado 01:20:13.0039762 UTC. Runner image ubuntu24/20261129.29. Resultado SYNTHETIC_FIXTURE_PASS, returncode 0, NO_STDERR, binding_before/after=true, empty_child_limits=true, fixture_cleanup=true, marker=ABSENT, namespace_attempted=false, transient_unit_attempted=true, runtime_authorized=false, unit_cleanup_verified=false.
- Limites configurados e lidos no filho vazio: cpu.max 100000 100000; memory.max 268435456; memory.swap.max 0; pids.max 64. Não são evidência de aplicação sob carga.

## Novo impedimento de integração

Cada job standard usa uma VM nova; não se podem somar estados operacionais de VMs diferentes como se constituíssem uma sandbox validada numa única execução. A documentação GitHub indica que os runners Linux têm sudo sem palavra-passe. O host/runner e o plano de controlo são parte da base de confiança, não uma fronteira que estes ensaios isolam. Não usar sudo.

O supervisor do ensaio #26 tem NoNewPrivileges=yes. O Linux impede que execve conceda privilégios por bits setuid/setgid quando NNP está ativo. Os helpers newuidmap/newgidmap usados no #24 estavam disponíveis como setuid. Não presumir que o mapping subordinado funciona se o mesmo setup for simplesmente deslocado para o serviço NNP. Não remover NNP do supervisor. Uma fase de bootstrap confiada, separada do payload, é apenas candidata a avaliação; não é adotada neste plano. A migração entre cgroups depende também de permissões no ancestral comum. Se o desenho exigir alteração de privilégios, permissões ou passagem fora dos limites autorizados, parar e obter decisão específica do PO. Não contornar o bloqueio com socket Docker/containerd partilhado.

## Próximo gate candidato: MLLM-INTEGRATED-SYNTH-01

Objetivo: qualificar o desenho de um ensaio único, com dados sintéticos e código confiado, antes de qualquer runtime real. Autorizar separadamente draft local, publicação e execução. A matriz seguinte é um contrato de aceitação proposto, não um programa executável.

| ID | Evidência exigida | Condição de bloqueio |
|---|---|---|
| I01 | Identidade do runner, versões e hashes dos executáveis e bibliotecas relevantes; nenhuma aquisição nova; proveniência/correlação com fornecedor antes de admitir runtime | Versão, integridade ou autoridade desconhecida para o componente que se pretende executar |
| I02 | Desenho explícito de bootstrap, supervisor e payload; fronteira de UID/GID e estado NNP de cada fase; helpers autorizados identificados | Necessidade de sudo, relaxamento de NNP do supervisor ou migração fora da subárvore própria não autorizada |
| I03 | Na mesma VM, binding composto MLLM-CG-EVIDENCE-02, limites do pai e filho, identidade do processo sintético e mapas reais | Divergência, ausência de controlo ou corrida não resolvida |
| I04 | Identidade subordinada do processo sintético, grupos/capacidades/NNP, ausência de descritores, credenciais e canais privilegiados não autorizados; tentativa negativa restrita a fixtures próprias | O payload pode alterar o supervisor, estado/runtime ou recursos fora da sua fronteira; prova incompleta mantém B03 bloqueado |
| I05 | Evidência de membership e de limites aplicáveis; se necessário, ensaio de enforcement estritamente limitado, aprovado separadamente, sem carga de terceiros | Readback isolado apresentado como enforcement; violação dos tetos 1 vCPU, 256 MiB, 64 tarefas, swap 0 |
| I06 | Terminação do processo e descendentes, remoção do filho, restauro de controladores, confirmação de recolha da unidade pelo gestor | Cleanup não confirmado; não reutilizar nem fazer retry automático |
| I07 | Registo sanitizado de resultados e revalidação financeira; nenhum segredo, código privado, artefacto externo ou inferência | Qualquer custo adicional ou incapacidade de confirmar a condição financeira |

## Delimitação e riscos

- Não repetir isoladamente os ensaios anteriores. Revalidar somente pré-requisitos necessários na mesma VM, porque cada job é descartável.
- IC-R02: risco inerente crítico, residual indeterminado. O runner privilegiado e outros processos do mesmo UID não foram isolados. A prova de limites configurados não resolve credenciais, isolamento de ficheiros/rede ou autoridade exclusiva. Alternativas: bootstrap segregado e aprovado, runtime rootless nativo com estado dedicado após qualificação de supply chain, ou abandonar esta via se não demonstrável sem violar os limites. PO é o responsável pela decisão; reavaliar em cada mudança de imagem/runtime.
- IC-R01/B02: supply chain do Copilot CLI continua BLOCKED. Não se admite execução real com base neste resultado. Identidade exata do runc/crun do runner não estabelecida pelo inventário #23; a documentação da imagem não substitui medição do binário. Licenciamento pendente.
- IC-R04/B04: zero custo adicional obrigatório; documentação de runner standard público favorável, reconciliação real pendente.
- Não há autorização para criar/publicar branch, executar workflow, adquirir imagens, instalar software, executar runtime, agentes ou inferência. Framework Coordinator e desenvolvimento permanecem suspensos. B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS; T16/QG11/QG12, IC-R01–R04 e todos os gates preservados. Progresso oficial 12/22; indicador funcional 10/11; 125/125 histórico separado.

## Fontes

- https://github.com/ajmeireles/engineering-lab/actions/runs/49050513334
- https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663401147
- https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663518956
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- https://docs.kernel.org/userspace-api/no_new_privs.html
- https://docs.kernel.org/admin-guide/cgroup-v2.html
- https://manpages.ubuntu.com/manpages/noble/man1/unshare.1.html
- https://manpages.ubuntu.com/manpages/noble/man1/newuidmap.1.html
- https://manpages.ubuntu.com/manpages/noble/man1/newgidmap.1.html
- https://github.com/systemd/systemd-stable/blob/v255.4/src/core/cgroup.c#L989-L1057
- https://github.com/actions/runner-images/blob/ubuntu24/20261129.29/images/ubuntu/Ubuntu2404-Readme.md (blob d8d8a04be2bed68f5856f7dcf4fe59bdb8a174bb; documento do fornecedor, não medição do host)

## Anexo B — desenho predecessor integral

# MLLM-INTEGRATED-SYNTH-01 — desenho de bootstrap segregado v0.1.0

13/12/2026 UTC | PROPOSTA DE ARQUITETURA, NÃO EXECUTÁVEL. Não autoriza instalação, publicação, execução, alteração de privilégios ou admissão de agentes.

## 1. Baseline e delta

Plano predecessor `MLLM-integrated-containment-plan-v0.1.0.md`, SHA256 `b8d6fc2387c0f8bd29a883fb5d0b34babd0f1ae8491353417564f4bbbbc658aa` conferido. Ensaio #26: commit `0339ac4217c67b2bb4e9611e519c06a22ca58816`, run 49050513334; configuração e leitura de limites num filho vazio e limpeza do filho PASS. Ensaio #24: mapping PASS em VM distinta. Não repetir isoladamente nem juntar estados de VMs diferentes. Este documento detalha somente I02–I04 e interfaces com I01/I05–I07. Não substitui os critérios I01–I07.

## 2. Escolha técnica proposta

| Via | Avaliação |
|---|---|
| Reutilizar helpers setuid dentro da unidade NNP=yes | Rejeitar: NNP impede ganho de privilégios por execve. |
| Mapear apenas o UID real do runner para UID interno 65534 | Rejeitar: não cria identidade externa subordinada distinta da autoridade do supervisor. |
| Remover NNP do supervisor | Rejeitar: não autorizado, elimina controlo previamente aprovado. |
| Bootstrap de mapping separado e transferência de referência a user namespace | Candidato preferencial para qualificação documental; supervisor e payload mantêm NNP. |
| Docker/containerd partilhado, sudo, escalada ou migração fora da subárvore própria | Rejeitar nesta via. |

Linux permite manter um namespace vivo através de um descritor aberto. O proprietário do namespace filho, visto a partir do namespace pai, possui autoridade nesse namespace filho; setns exige a capacidade apropriada no namespace alvo e processo de thread única sem CLONE_FS partilhado. NNP não é isolamento geral, não impede todas as alterações de credenciais fora de execve. O ingresso no namespace concede capacidades locais e precisa de uma fase confiada de redução de privilégios. Não se presume que o LSM do runner permita esta operação.

## 3. Sequência proposta e limites

A. **Admissão documental I01:** identificar os executáveis efetivamente instalados (Python, systemd-run/systemctl, util-linux/unshare, uidmap helpers, bibliotecas e kernel), hashes, versões, atributos, fontes e licenças; correlacionar com distribuição; não executar runtime nem adquirir software. Não confundir metadados da imagem com atestação do binário. Sem acesso a dados privados. Se houver divergência, parar.

B. **Bootstrap confiado, temporário, separado do supervisor:** única fase candidata a usar os helpers setuid já instalados para mapping subordinado. Unidade própria com limites 1 vCPU, 256 MiB, 64 tarefas, swap 0; mesma janela curta/timeout, ambiente mínimo, somente código sintético revisto. NNP do bootstrap precisa ser compatível com os helpers (NNP=0); isto é uma NOVA decisão de escopo, ainda não autorizada. Não é uma exceção para supervisor ou payload. Sem sudo, sem alteração de setuid/permissões, sem instalação. Obter referência de namespace e confirmar mapas e identidade de proprietário; não executar payload no bootstrap. Fixar referência por descritor, não confiar apenas em PID numérico. Fechar canais e terminar/recolher bootstrap antes de iniciar a unidade supervisor. Se não for possível entregar descritor e demonstrar término sem perder namespace, bloquear. Não admitir simultaneidade de duas unidades com limites independentes que possa duplicar os tetos.

C. **Handoff:** avaliar passagem de um único descritor nsfs validado pelo orquestrador confiado. A transferência bootstrap→orquestrador ainda requer escolha de mecanismo e aprovação; uma socketpair local privada com SCM_RIGHTS é candidata, não autorizada. Não expor listener, socket do runtime, serviços de terceiros ou descritores arbitrários. Verificar tipo CLONE_NEWUSER, identidade de inode, origem/owner, mapas esperados e número exato de descritores. Não aceitar referência externa nem path recebido de dados não confiados. A referência mantém o namespace vivo após a saída do holder. Não persistir bind mount. Fechar todas as cópias na limpeza; não afirmar destruição completa se outro processo privilegiado puder manter referência.

D. **Supervisor com NNP=yes:** unidade transitória distinta, mesmos limites e critério MLLM-CG-EVIDENCE-02 completo. Possível transporte orquestrador→unidade via systemd-run --pipe e StandardInputFileDescriptor, usando o bus próprio já qualificado. O upstream v255.4 suporta passagem genérica de FD, mas nsfs específico e pacote Ubuntu ainda não foram testados. NNP=1 medido no processo e propriedade NNP=yes obrigatória; não alterar propriedade para resolver mapeamento. Validar o descritor antes de qualquer uso, fechar ou substituir stdin quando deixar de ser necessário. A unidade não deve herdar canais do bootstrap além do FD explicitamente admitido. Criar e validar filho vazio antes de executar qualquer fixture. A própria unidade permanece em namespace de utilizador original; somente o futuro filho confiado ingressaria no namespace preparado.

E. **Fixture futura (não autorizada):** filho confiado bloqueado por barreira até confirmação externa de identidade/membership e limites. Apenas migração dentro da subárvore própria, se aprovada; nunca atravessar ancestral fora da delegação. Ingresso no namespace e redução irreversível para UID/GID 65534 subordinados, grupos suplementares vazios, capacidades efetivas/permitted/inheritable/ambient e bounding set zeradas, NNP=1, sem descritores nsfs/cgroup/bus ou de controlo herdados, nenhum acesso a credenciais. A redução precisa de verificação externa e interna; não presumir que NNP sozinho elimina capacidades. Verificar seccomp, rede, ficheiros e restantes controlos K-R6 antes de admitir qualquer agente. Se faltar algum controlo, não libertar barreira; não usar payload real. Não executar testes de carga neste primeiro delta.

F. **Cleanup:** confirmação de terminação e descendentes, remoção do filho vazio, restauro exato de controladores, recolha das duas unidades e confirmação de fecho de todos os FDs conhecidos. Nenhum retry automático. VM descartável é proteção adicional, não substitui prova de cleanup. Registar fases e booleans sanitizados, não PID, mapas externos, paths privados ou stderr bruto. Separar PASS de configuração/membership de enforcement sob carga.

## 4. Critérios de decisão e falha

| Critério | Evidência futura exigida | Bloquear se |
|---|---|---|
| H01 | Identidade de fornecedor e medições I01 | Componente desconhecido ou alteração da baseline |
| H02 | Bootstrap limitado, helpers exatos, saída e recolha confirmadas | NNP do supervisor alterado, unidade não recolhida, fase fora dos limites |
| H03 | Uma referência nsfs, tipo/owner/inode e mapas vinculados | Referência não validada, race ou descritor extra |
| H04 | NNP=yes no gestor e NNP=1 kernel, identidade composta do supervisor | Falha de binding, divergência ou ausência de controlo |
| H05 | Filho com UID/GID subordinado real, membership e capacidades verificadas antes de release | Credenciais, descritores ou autoridade indevida; nenhum payload executado |
| H06 | Restauro e recolha das unidades; todos os FDs conhecidos fechados | Limpeza incompleta ou estado desconhecido |
| H07 | Evidência sanitizada e condição financeira confirmada | Custo adicional, ausência de confirmação ou logs indevidos |

O H05 não equivale à totalidade de B03: não prova exclusividade contra processos do mesmo UID, gestor de serviços, host privilegiado ou plano de controlo. O teste de enforcement sob carga I05 e isolamento completo I04 continuam separados. Não modificar `NoNewPrivileges=yes` nem dispensar o marcador/critério composto já aprovado.

## 5. Evidências documentais novas

- systemd-stable v255.4 `src/run/run.c` blob 88eca0fd6d172c1d68bc0473b65c92326ee735b5, L64, L822–830: `--pipe` usa STDIN/STDOUT/STDERR via propriedades D-Bus com tipo `h`. https://github.com/systemd/systemd-stable/blob/v255.4/src/run/run.c#L822-L830
- `src/core/dbus-service.c` blob cc478f44b5431648f88dd70ee9b1fb35e49fe8a9, L480–505: setter lê FD D-Bus e duplica com F_DUPFD_CLOEXEC; L683–684 associa stdin. https://github.com/systemd/systemd-stable/blob/v255.4/src/core/dbus-service.c#L480-L505
- `src/core/exec-invoke.c` blob 28d61423181c8d5717b31282bf58e90ffd11a947, L386–387: dup2 do stdin recebido. https://github.com/systemd/systemd-stable/blob/v255.4/src/core/exec-invoke.c#L386-L390
- https://docs.kernel.org/userspace-api/no_new_privs.html — NNP irreversível, herdado, não impede alterações que não envolvem execve.
- https://man7.org/linux/man-pages/man2/setns.2.html ; https://man7.org/linux/man-pages/man7/user_namespaces.7.html ; https://man7.org/linux/man-pages/man7/namespaces.7.html — semântica de namespace e FD.
- https://manpages.ubuntu.com/manpages/noble/man1/newgidmap.1.html — versão documentada coincide com uidmap inventariado, checks de owner e ranges. A página noble newuidmap não foi recuperada nesta consulta; não pressupor suporte de fd:N nessa versão.
- https://www.freedesktop.org/software/systemd/man/255/systemd.exec.html — NNP por serviço.
- https://docs.kernel.org/admin-guide/cgroup-v2.html — delegação e permissões de migração.

## 6. Parecer e autorização necessária

READY FOR DESIGN AUTHORIZATION; BLOCKED FOR EXECUTION. Proposta de avaliação/draft local de bootstrap segregado e handoff, sem autorização implícita de executar fase NNP=0, criar namespace, socketpair, unidade ou migrar processos. PO decide explicitamente o novo desenho. Não há novos testes operacionais nem artefacto executável. Publicação, execução, migração/carga e admissão real exigem decisões próprias. IC-R02 inerente crítico, residual indeterminado; novo risco de bootstrap e handoff, mitigado por identidade, escopo, limites, separação sequencial, verificação de cleanup e fail-closed, ainda não demonstrado. Alternativa: abandonar esta via se não conseguir preservar limites e NNP. Rever perante alteração de imagem/kernel/pacote ou qualquer desvio. B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS; IC-R01–R04, T16/QG11/QG12, todos gates e suspensões preservados. 12/22 oficial; 10/11 funcional indicativo; 125/125 histórico separado. Custo real não reconciliado; nenhuma execução iniciada neste passo.

## Anexo C — riscos adicionais preservados da v0.1.0

## Registo de riscos (estimativas qualitativas preliminares, não aceites)
| Risco | Importância / probabilidade / impacto | Mitigação | Residual e alternativa / reavaliação |
|---|---|---|---|
| R01 autoridade residual ou bootstrap reutilizável | Crítica / indeterminada / crítico | Separação, encerramento, ausência de canais e credenciais | Indeterminado; alternativa: ambiente pré-provisionado elegível; rever antes de ensaio |
| R02 corrida na entrega ou colocação inicial | Crítica / indeterminada / crítico | Prova de identidade e colocação atómica antes de workload | Indeterminado; abortar se não demonstrável; rever desenho de lifecycle |
| R03 limites não efetivos ou delegação insuficiente | Alta / indeterminada / alto | Verificar hierarquia e leitura efetiva | Indeterminado; runner alternativo com contenção nativa; rever antes de carga |
| R04 limpeza incompleta da unidade ou controladores | Alta / indeterminada / alto | Snapshot, teardown restrito e prova de ausência | Indeterminado; VM descartável elegível; rever após evidência de limpeza |
| R05 custos, acesso externo ou credenciais inadvertidos | Alta / indeterminada / alto | Gate explícito de orçamento e isolamento | Indeterminado; execução offline em ambiente elegível; rever antes de autorização |
| R06 divergência da baseline ou regressão histórica | Alta / indeterminada / alto | Reconciliar commit, manifesto e todos os gates oficiais | Indeterminado; manter baseline anterior intacta; revisão independente |


## Changelog v0.1.1
Recuperação dos dois predecessores com hashes oficiais coincidentes, inspeção dirigida K-R6, correção de omissões do draft, inclusão literal dos gates I/H e matriz aditiva IS. Nenhum teste operacional, publicação ou alteração de privilégios. Próximo passo: revisão estática independente e reconciliação exaustiva dos controlos K-R6 e restantes gates antes de solicitar qualquer autorização operacional. Parecer: DRAFT RECONCILED WITH LIMITATIONS / BLOCKED FOR EXECUTION.
