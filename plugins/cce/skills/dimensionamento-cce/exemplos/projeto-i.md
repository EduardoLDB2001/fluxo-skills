# Projeto I — PWA de eventos e turismo com mapa

**Situação:** em execução (fechado em junho de 2026). **Vendido:** cerca de 14 semanas, estimado pelo valor do contrato (ver *Vendido × realizado*). **Realizado:** ainda não medido.

## O que era
Guia de eventos, turismo e gastronomia de uma região, centrado num mapa de locais, com conteúdo curado pela equipe do cliente. Mesmo tipo de produto do Projeto A. PWA com painel de gestão no mesmo código. Perfis: visitante, usuário cadastrado e admin.

## Por que está aqui
Em 17/11/2026 a área de projetos criticou a skill ao dimensionar um projeto parecido, um pouco maior: a régua deu um preço cerca de 60% acima do esperado e, comparada com este projeto, a skill concluiu que ele "estava escopado errado". A crítica tinha três partes:
1. **Jornadas pequenas superestimadas.** Roteiros e favoritos levaram no máximo 2 dias neste projeto; a régua dava 1,375 semana para cada (0,69 sprint).
2. **Contagem inconsistente com o precedente.** O mesmo mapa com pinos, filtros e "perto de mim" contou 1 fluxo aqui e 2 no projeto novo.
3. **Jornadas que ninguém confirmou** entraram na conta do projeto novo, que ainda não tinha apresentação do protótipo.

O que mudou na régua por causa disso está no *Registro das fontes* de `regua-dimensionamento.md` (23/11/2026). Uma regra nova também: a skill nunca conclui que um projeto vendido ou terminado "estava escopado errado" (`SKILL.md`, passo 5).

## Como a régua classifica hoje

| Fator | Classificação | Origem |
|---|---|---|
| Formato | PWA (painel no mesmo código) | crítica da área de projetos |
| Níveis de acesso | visitante, usuário e admin → 2 a 5 com poucas diferenças (como no Projeto A) | crítica da área de projetos; precedente Projeto A |
| Fluxos comuns | 5: mapa com pinos, filtros e "perto de mim"; ficha do local; cadastro e edição do conteúdo; taxonomia e curadoria; dashboard de uso (tela exclusiva do admin) | palpite, média confiança |
| Fluxos simples | 4, todas acessórias (o guia entrega o pedido sem elas): home com seções, roteiros, favoritos, avisos dentro do app | roteiros e favoritos: área de projetos ("no máximo 2 dias"); home e avisos: palpite pelo critério de `fatores/F3-desenvolvimento.md`, 3.1 |
| Integrações | API de mapa (uni, doc) | crítica da área de projetos |
| Demais fatores | nenhum | — |

## Resultado da régua

| Fase | Mín | Central | Máx |
|---|---|---|---|
| F1 Imersão e setup | 1,5 | 2 | 2,5 |
| F2 Acesso e login | 0,5 | 1 | 1,5 |
| F3 Desenvolvimento (x1,1) | 7,1 | 9,58 | 12,55 |
| F4 Testes com cliente | 1 | 1,5 | 2 |
| F5 Deploy | 0,5 | 0,5 | 1 |
| **Faixa** | **11** | **15** | **20** |

Recomendação de venda: 16 semanas (8 sprints).

**Antes da revisão de 23/11/2026** a skill dava 19 semanas no provável (vender 20): 9 fluxos comuns, inclusive os pequenos, e login com 2 semanas.

## Vendido × realizado
- **Vendido:** o valor do contrato, pela regra de preço da época (semanas × 2 analistas × R$ 1.440, antes de 23/10/2026), equivale a cerca de 14 semanas. **A confirmar** com a área de projetos: se houve desconto comercial, o vendido em semanas foi maior.
- **Comparar em semanas, nunca em reais:** a regra de preço mudou em 23/10/2026 (R$ 2.160 por analista-semana, com 1 analista na imersão e no deploy). O mesmo prazo vale outro preço hoje.
- **Realizado:** não medido. Quando terminar, registrar as semanas reais e, se der, o tempo das jornadas pequenas (roteiros, favoritos, avisos, home). É o dado que confirma ou corrige o peso provisório do fluxo simples (D6).

## Lição para a régua
A leitura das calls quebra o produto em jornadas mais finas do que a contagem dos projetos calibrados, que vinha das tasks do Notion. No Projeto A, o mesmo tipo de guia contou 4 fluxos grandes, e favoritos ou roteiros cabiam dentro deles. Contar cada jornada pequena como um fluxo comum soma semanas que o time não gasta. Daí o fluxo simples.

## Entrada da régua

O JSON que o script lê (`python ../scripts/calcular_faixa.py projeto-i.md`). O script usa o primeiro bloco `json` deste arquivo.

```json
{
  "projeto": "Projeto I (PWA de eventos e turismo com mapa)",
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
  "niveis_acesso": "2-5-poucas",
  "multitenancy": "nao",
  "fluxos_comuns": 5,
  "fluxos_simples": 4,
  "fluxos_rn_especifica": 0,
  "features_atipicas": 0,
  "formatos": [
    "pwa"
  ],
  "integracoes": [
    "uni_doc"
  ],
  "dependencia_dados": false,
  "offline": "nao",
  "volume_alto": false,
  "rn_critica": false,
  "deploy_infra_cliente": false,
  "lojas": "nao"
}
```
