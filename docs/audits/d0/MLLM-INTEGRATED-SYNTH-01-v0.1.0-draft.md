# MLLM-INTEGRATED-SYNTH-01 — v0.1.0-draft
Data: 2026-12-13 | Estado: DRAFT LOCAL / NOT EXECUTED / NOT AUTHORIZED TO RUN

## Autorização e proveniência
Autorização do PO: preparação local exclusiva do draft de integração e avaliação do desenho segregado. Proibidos publicação, execução do ensaio, alterações de privilégios/permissões, instalação, custos adicionais, agentes reais e inferência. Coordinator e desenvolvimento permanecem suspensos. Este documento é um contrato declarativo, não um script executável. Baseline recuperada do histórico: evidência sintética cgroup CPU 1 vCPU, memória 256 MiB, 64 processos, swap zero; criação, leitura, remoção de filho vazio e restauro dos controladores reportados PASS; limpeza da unidade systemd não comprovada. Não equivale a validação integrada. Commit e inventário integral de gates não reconfirmados nesta sessão.

## Contrato de integração proposto
- Fase A: bootstrap segregado, com autoridade própria estritamente delimitada, para preparar os mapeamentos UID/GID de um namespace candidato. Nenhuma concessão de privilégios novos; se a autoridade existente for insuficiente, abortar. Não transferir a autoridade, descritores privilegiados, credenciais ou canais de controlo para o supervisor. Não aceitar mapeamentos arbitrários nem identidade do host privilegiada. O desenho não presume que a passagem de contexto seja tecnicamente viável.
- Fase B: fronteira de entrega. Verificar identidade, mapeamentos efetivos, associação inequívoca ao objeto preparado, ausência de autoridade residual e encerramento do bootstrap. Sem aprovação de todos os predicados, não iniciar workload. A transição precisa de prova de ausência de corrida e de fuga de capacidades.
- Fase C: supervisor independente com NoNewPrivileges=yes desde a sua criação, confirmação efetiva do estado e herança pelos descendentes. Nunca desativar este controlo nem usar o bootstrap como mecanismo de elevação do supervisor. Separação de identidade e autoridade deve ser comprovada; nenhum acesso a interfaces de controlo privilegiadas.
- Fase D: contenção no cgroup v2 delegado, com limites impostos antes de qualquer workload autorizado: cpu.max equivalente a 1 vCPU; memory.max=268435456; pids.max=64; memory.swap.max=0. Confirmar limites efetivos dos antecessores, delegação e identidade; garantir que não existe janela de execução sem limites. Sem migração de processos não autorizada. O mecanismo de colocação inicial é uma dependência de desenho ainda não resolvida.
- Fase E: observação futura exclusivamente sintética, com provas de limites, identidade, isolamento e ausência de credenciais/rede externa. Testes sob carga exigem autorização separada.
- Fase F: teardown idempotente; comprovar ausência de processos/descendentes, remoção de objetos criados, restauro exato dos controladores previamente existentes e remoção da unidade transitória. Não tocar em recursos alheios; falha de limpeza bloqueia promoção.

## Gates candidatos (aditivos; não substituem os gates oficiais)
| Gate | Evidência exigida | Estado |
|---|---|---|
| IS01 | Baseline oficial, commit e gates históricos reconciliados | PENDING |
| IS02 | Autoridade bootstrap mínima, separada e sem alteração de permissões | PENDING |
| IS03 | Identidade, UID/GID, fronteira de entrega e ausência de corrida | PENDING |
| IS04 | NoNewPrivileges=yes no supervisor e descendentes; sem autoridade residual | PENDING |
| IS05 | Limites efetivos e colocação inicial sem janela desprotegida | PENDING |
| IS06 | Integração na mesma VM e identidade inequívoca do cgroup | PENDING |
| IS07 | Limites sob carga sintética autorizada; sem inferência | NOT AUTHORIZED |
| IS08 | Limpeza integral, incluindo unidade systemd e restauro | PENDING |
| IS09 | Zero custos adicionais, sem rede externa ou acesso a dados privados no ensaio | PENDING |
| IS10 | Revisão independente, regressões e autorização explícita PO | PENDING |

## Registo de riscos (estimativas qualitativas preliminares, não aceites)
| Risco | Importância / probabilidade / impacto | Mitigação | Residual e alternativa / reavaliação |
|---|---|---|---|
| R01 autoridade residual ou bootstrap reutilizável | Crítica / indeterminada / crítico | Separação, encerramento, ausência de canais e credenciais | Indeterminado; alternativa: ambiente pré-provisionado elegível; rever antes de ensaio |
| R02 corrida na entrega ou colocação inicial | Crítica / indeterminada / crítico | Prova de identidade e colocação atómica antes de workload | Indeterminado; abortar se não demonstrável; rever desenho de lifecycle |
| R03 limites não efetivos ou delegação insuficiente | Alta / indeterminada / alto | Verificar hierarquia e leitura efetiva | Indeterminado; runner alternativo com contenção nativa; rever antes de carga |
| R04 limpeza incompleta da unidade ou controladores | Alta / indeterminada / alto | Snapshot, teardown restrito e prova de ausência | Indeterminado; VM descartável elegível; rever após evidência de limpeza |
| R05 custos, acesso externo ou credenciais inadvertidos | Alta / indeterminada / alto | Gate explícito de orçamento e isolamento | Indeterminado; execução offline em ambiente elegível; rever antes de autorização |
| R06 divergência da baseline ou regressão histórica | Alta / indeterminada / alto | Reconciliar commit, manifesto e todos os gates oficiais | Indeterminado; manter baseline anterior intacta; revisão independente |

## Changelog e decisão
v0.1.0-draft: contrato declarativo de bootstrap segregado, fronteira de entrega, supervisor protegido, contenção e teardown; gates candidatos e riscos. Nenhum risco aceite em nome do PO. Nenhuma alteração a repositórios ou branches. Nenhum teste do sistema alvo efetuado. Nenhuma prova de custo ou integração nova produzida. Parecer: DRAFT PREPARED / BLOCKED FOR EXECUTION. Próxima etapa candidata: reconciliação documental e revisão estática independente antes de qualquer pedido de autorização de execução.
