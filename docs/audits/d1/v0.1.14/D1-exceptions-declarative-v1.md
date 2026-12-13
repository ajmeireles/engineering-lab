# D1 — resolução contextual e cobertura declarativa (13/12/2026)
Delta documental; sem promoção de gates. Baseline v0.1.3 e matriz anterior preservadas. Fonte K-R6 SHA-256 3e285023e69184e6af61f2b6c3c6166822f4593804a69e17a1f44e31dd2e87c8.

## Exceções
| ID | Contexto AST | Disposição proposta |
|---|---|---|
| K-021 | AGENT, need(), linha 6; 71 chamadas diretas, 71 labels constantes | Helper transversal de rejeição; herda os gates dos chamadores, não um controlo I04 autónomo. |
| K-159 | HOST, check(), linha 15; 173 chamadas diretas, 171 labels constantes | Helper transversal de rejeição; herda gates dos chamadores. Dois labels dinâmicos: L1202 META_STATUS_ + status (metadados online, D2 nativo); L1264 operator_field valid(value), label (atestação, manter por contexto do chamador). |

Contagem AST de chamadas diretas por nome, não prova cobertura dinâmica ou ausência de aliases. Sem executar/importar K-R6. Distribuição candidata dos 103 registos: 48 princípios D1/D2, 53 D2 nativos, 2 helpers transversais; nenhum dos dois removido. Restantes 260 não reclassificados.

## Cobertura declarativa D1 — requisitos de aceitação, não resultados
| Gate | Evidência a exigir | Bloqueio residual |
|---|---|---|
| I01/H01 | Identidade, versões, hashes e proveniência dos componentes efetivos | Manifesto da imagem não basta; inventário real pendente |
| I02/H02 | Separação de fases, limites sequenciais, decisão específica sobre bootstrap e helpers | NNP=0 candidato não autorizado; NNP supervisor obrigatório |
| I03/H03/H04 | Identidade e binding composto na mesma VM; mapas, referência validada | #24/#26 em VMs distintas; não compor PASS |
| I04/H05 | Identidade subordinada, grupos e capacidades, NNP, fronteiras de ficheiros/volumes, descritores, credenciais, rede e chamadas ao sistema | Nenhuma equivalência automática Docker/runner; nenhuma exceção de egress herdada |
| I05 | Membership e limites 1 vCPU / 256 MiB / 64 tarefas / swap 0 | Readback não é enforcement; carga necessita autorização separada |
| I06/H06 | Recolha integral, fecho de FDs, remoção, restauro e confirmação pelo gestor | #26 não comprovou cleanup de unidade |
| I07/H07 | Recibo sanitizado, identidade, referências e condição financeira | Evidência histórica de orçamento reutilizada; não garante estado futuro |

Ambos IS10 preservados, assim como todos os requisitos I/H/IS, BR01–07, IC-R01–04, R01–06 e gates históricos. Esta tabela é um índice, não substitui os critérios normativos. F02/F05 continuam abertos. B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS. Não autoriza preparação executável, publicação, execução, alteração de privilégios ou inferência. Próxima ação documental: revisão independente dirigida do delta e confirmação dos controlos declarativos não indexados, sem repetir MLLM-AUD-001 nem #24/#26.

Fontes: baseline v0.1.3, D1-review-delta-v1.md, F02-D1-semantic-delta-v1.csv; GitHub https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663572831 ; https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7664544309 ; https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7665300494 .
