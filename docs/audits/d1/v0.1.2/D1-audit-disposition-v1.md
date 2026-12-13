# MS-INTEGRATED-D1-01 — disposição técnica e especificação estática D1 v1
13/12/2026 UTC | ChatGPT GPT-6.2 | delta documental, não auditoria independente | BLOCKED FOR EXECUTION

## Continuidade
Fonte oficial anterior: https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7665300494 . Parecer recebido pelo PO: APPROVE WITH CONDITIONS FOR D1 CANDIDATE PREPARATION, sem execução ou admissão. A auditoria não inspecionou bytes locais. SHA-256 do parecer recebido: 177d4157e691039ed503f890ad5d139b7d46fe02469f894a14b9c6f622e0c486 (não publicar texto integral). Baseline v0.1.3: 75dec018e43b8205e669817be82baf0dc5f0a15df8a67fa15ec70544f5b870f8. Verificação local dos manifestos v0.1.3 (7/7), directed-evidence (3/3), D1-review-delta (3/3), D1-exceptions (3/3), todos PASS; entradas sobrepostas, não somar como testes. Sem execução/importação de código do projeto.

## Disposição dos findings
| Finding | Disposição | Estado |
|---|---|---|
| D1-F01 | Bytes locais coincidem com manifesto e digest do checkpoint 7664166335. Revisão externa dos bytes ainda pendente. | PARCIAL — integridade local PASS |
| D1-F02 | Preservar os 363 registos e revisão dos 103 candidatos; duas funções transversais não removidas. Anexo D1-normative-map-v1.csv transcreve os 14 I/H e 11 entradas IS com âncoras distintas; não é equivalência semântica integral K-R6. | ABERTO |
| D1-F03 | Mapa liga critérios às evidências e relações históricas candidatas QG/B/IC-R; A260 e 7664544309 não autorizam equivalência automática. Ambas IS10 mantidas literalmente (L40 e L50). Definições históricas em falta não inventadas. | PARCIAL |
| D1-F04 | Separação de autoridade e identidade subordinada na mesma VM permanecem critérios, não resultados. | BLOCKED |
| D1-F05 | Readback de filho vazio e cleanup parcial do #26 não provam enforcement nem recolha da unidade. | BLOCKED |
| D1-F06 | Recibo sintético separado de resultado real Copilot; recolha real só após B02/B03, condição financeira e T16. | ABERTO; D2/turno real, não dispensado |

## Especificação estática do candidato — sem código executável
A baseline v0.1.3 e anexos prevalecem. Identidade e proveniência dos componentes efetivos devem ser fixadas antes de admissão; versões observadas nos ensaios históricos não são pins automaticamente válidos. Sem nova aquisição. A proposta de bootstrap segregado permanece não autorizada operacionalmente; NNP=1 no supervisor obrigatório; nenhuma alteração de privilégios. Critérios I02–I04/H02–H05 exigem evidência de autoridade, binding, identidade efetiva e fronteiras na mesma VM, sem somar resultados de VMs distintas. I05 exige membership e limites agregados 1 vCPU / 256 MiB / 64 tarefas / swap0; enforcement sob carga é autorização distinta. I06/H06 exigem terminação e recolha integral verificadas. I07/H07 exigem recibo sanitizado e condição financeira; recuperar evidência histórica sem repetir capturas, sem presumir garantia futura. Em qualquer incerteza: bloquear sem retry, sem relaxar gates.

Recibo D1: reutilizar esquema F04 da baseline e contrato funcional 7614233405, registar identificador, origem observada, bytes/digest exatos quando aplicável, estado terminal, run/job/commit e limites. Não equiparar recibo de workflow a resposta de modelo; 11/11 verificações do Coordinator continuam sintéticas. Nenhum modelo chamado.

## Próxima decisão
Consolidação D0 realizada parcialmente: matriz normativa com 25 linhas, contrato estático, manifesto de evidências. Não declarar F02/F05 fechados. Próximo delta: revisão dirigida dos bytes e da matriz, completar lacunas históricas materiais D1 e decisão específica PO para preparação executável inativa quando requisitos documentais suficientes; autorização separada para publicação e execução. Não repetir auditoria geral, K-R5-R1, P0-A, #24/#26 ou 125 testes históricos. B02/B03 BLOCKED, B04 PASS WITH LIMITATIONS; T16/QG11/QG12, IC-R01–R04, BR01–07, R01–06 e restantes gates preservados. 12/22 oficial, 10/11 funcional indicativo. Coordinator e Financial Master suspensos. Sem alterações a código, workflows, privilégios ou custos adicionais.
