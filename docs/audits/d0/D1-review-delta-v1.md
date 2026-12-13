# D1 — revisão dirigida dos candidatos F02 (13/12/2026)
Baseline v0.1.3 preservada. Revisão documental proposta, não aprovação. Fonte: F02-phase-disposition-v1.csv; apenas os 103 candidatos D1+D2 revistos, restantes 260 preservados sem reclassificação. As expressões foram lidas individualmente e agrupadas por semântica de controlo, não por equivalência de implementação.

- D1_PRINCIPLE_D2_NATIVE: 48
- D2_NATIVE: 53
- UNRESOLVED: 2

D2_NATIVE significa que a verificação concreta é específica da rota histórica, não que o requisito de segurança subjacente deixe de se aplicar a D1. D1_PRINCIPLE_D2_NATIVE exige evidência independente no novo ambiente. UNRESOLVED mantém bloqueio até inspeção do contexto. Não há promoção de gates. A classificação continua candidata, não exaustiva.

## Condições não substituíveis
I01/H01: identidade e proveniência dos componentes efetivamente utilizados. I02/H02: autorização separada e fronteira bootstrap/supervisor, NNP supervisor obrigatório. I03/H03/H04: binding composto e identidade na mesma VM. I04/H05: identidade subordinada real, fronteira de ficheiros, credenciais, descritores, rede e chamadas ao sistema. I05: membership e limites 1 vCPU / 256 MiB / 64 tarefas / swap 0; readback não prova enforcement. I06/H06: recolha integral pelo gestor e fecho de descritores. I07/H07: evidência sanitizada e condição financeira. Ambos IS10 preservados. Sem equivalência automática entre Docker e runner.

## Continuidade oficial
https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7664544309 — QG históricos e controlos declarativos.
https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7665300494 — primeiro recibo real Copilot depende de B02/B03, condição financeira e T16.
https://github.com/ajmeireles/engineering-lab/issues/10#issuecomment-7663572831 — #26 sintético; não repetir isoladamente.

F02 permanece aberto: faltam revisão de contexto das exceções genéricas, controlos declarativos e restantes candidatos. F05 parcial; F06 evidência histórica preservada, B04 PASS WITH LIMITATIONS. Não autoriza preparação executável D1, publicação, execução, alteração de privilégios ou inferência. Próxima revisão: resolver exceções e cobertura declarativa e obter parecer independente dirigido sobre o delta, sem repetir MLLM-AUD-001. B02/B03 BLOCKED. Financial Master e Coordinator suspensos. Nenhum teste histórico executado.
