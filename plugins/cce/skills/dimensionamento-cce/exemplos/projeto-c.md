# Projeto C — plataforma de saúde (web + app)

**Situação:** entregue, com atraso registrado na base. **Vendido:** 11 semanas (+2 off). **Realizado:** 6 sprints (~14 semanas), com "terminar os testes" ainda não iniciada.

## O que era
Calcula um índice científico a partir de diários preenchidos pelo usuário e cruza o resultado com um questionário validado. Dashboard web + app do usuário final (testado no Expo; a publicação nas lojas não foi encontrada). Clientes do meio acadêmico, com orçamento curto. O escopo foi reescopado 2 vezes antes do contrato para caber no orçamento.

## Como a régua classificou

| Fator | Classificação | Origem |
|---|---|---|
| Formato | Web + app (2 códigos); todos os fluxos como `compartilhado` (palpite: a ficha não diz em que código cada jornada vive) → x1,4 | kick-off, planning S5 |
| Níveis de acesso | 5 perfis (dois níveis de admin, profissionais de duas áreas e paciente); um perfil profissional tem cadastro pendente/rejeitado que bloqueia rotas → 2 a 5 com grandes diferenças | plannings S1 e S5 |
| Fluxos | 3 comuns (diário, questionário, gestão e dashboards por perfil) + 1 com RN específica (cálculo do índice, "100% fidedigno", mínimo de 7 registros) | hand-off; contagem de fluxos = palpite |
| Dependência de dados | base pública de referência + importação e exportação de CSV, com conversão de unidades | plannings S2–S4 |
| RN crítica | sim (fórmula científica das clientes) | hand-off |
| Atípico | **não**: o que é incomum é a fórmula, já contada como RN específica | regra "atípico ≠ RN" |
| Lojas | não (só mapeamento na S5) | planning S5 |

**Fluxo simples:** Nenhum fluxo é simples: diário e questionário são jornadas centrais (regra de 23/11/2026).

## Resultado da régua

| Fase | Mín | Central | Máx |
|---|---|---|---|
| F1 Imersão e setup | 1,5 | 2 | 2,5 |
| F2 Acesso e login | 1,5 | 2 | 2,5 |
| F3 Desenvolvimento (x1,4) | 8 | 10,95 | 13,9 |
| F4 Testes com cliente | 1,5 | 2 | 3 |
| F5 Deploy | 0,5 | 1 | 1,5 |
| **Faixa** | **13** | **18** | **24** |

## Vendido × realizado
- **Vendido (11) abaixo do piso da régua (13).** O projeto atrasou (~14 semanas) e ainda ficou com os testes por terminar.
- No real, setup e login andaram juntos na S1 (~2 semanas, aproveitando o monorepo template), o desenvolvimento ocupou S2–S5 (~9 semanas, com deploy web na S3) e a entrega ficou na S6 (1 semana).
- Conclusão das sprints: S1 Over, S2 Under (base externa e CSV não iniciados), S3 Delivery, S4 e S5 Over, S6 Delivery.

## Lição para a régua
1. **Vender abaixo do piso atrasa.** O caso mais claro da base.
2. **Viés conhecido da régua:** o provável (18) ficou ~3 semanas acima do realizado (~14 + testes pendentes), porque o time juntou setup e login. Não corrigido com um único projeto. Se outros projetos repetirem o padrão, reduzir F1 + F2 quando o template for usado sem mudanças.
3. Os dados externos foram justamente a sprint em *Underdelivery* → o fator "dependência de dados" se justifica.
4. Retro S1: codar na main, cuidado com IA, dailies faltando. As outras retros estão vazias, então a causa do atraso não foi registrada.

## Entrada da régua

O JSON que o script lê (`python ../scripts/calcular_faixa.py projeto-c.md`). O script usa o primeiro bloco `json` deste arquivo.

```json
{
  "projeto": "Projeto C (plataforma de saúde web + app)",
  "f0": {
    "stack_exigida_fora_da_lista": false,
    "sla_ou_sustentacao": false,
    "infra_cliente_sem_acesso": false,
    "multa_por_atraso": false,
    "feature_sem_referencia_nem_doc": false,
    "hardware": false,
    "prazo_exigido_semanas": null
  },
  "demanda_pouco_detalhada": false,
  "atipico": false,
  "stack_fora_template": false,
  "niveis_acesso": "2-5-grandes",
  "multitenancy": "nao",
  "fluxos_comuns": 3,
  "fluxos_simples": 0,
  "fluxos_rn_especifica": 1,
  "features_atipicas": 0,
  "formatos": [
    "web",
    "app"
  ],
  "fluxos_por_formato": {
    "web": {
      "comuns": 0,
      "simples": 0,
      "rn_especifica": 0,
      "atipicas": 0
    },
    "app": {
      "comuns": 0,
      "simples": 0,
      "rn_especifica": 0,
      "atipicas": 0
    },
    "compartilhado": {
      "comuns": 3,
      "simples": 0,
      "rn_especifica": 1,
      "atipicas": 0
    }
  },
  "integracoes": [
    "template"
  ],
  "dependencia_dados": true,
  "offline": "nao",
  "volume_alto": false,
  "rn_critica": true,
  "deploy_infra_cliente": false,
  "lojas": "nao"
}
```
