# Prévias do aprofundamento (v0, a validar)

A reunião de Aprofundamento é a reunião seguinte ao Diagnóstico: mostra o protótipo tela a tela e valida fluxos, requisitos e escopo antes da proposta. **Hoje é prática sugerida, não etapa oficial de CCE [aberto, a confirmar com Augusto].** Sem detalhamento de equipe.

Três materiais, todos gerados do mesmo JSON da proposta por `scripts/gerar_previas.py`. Nada é inventado: o que não está no JSON vira pergunta ou **[aberto]**.

| Material | Quando | Comando |
|---|---|---|
| `[Roteiro Aprofundamento] {projeto}.md`: contextualização com as falas do cliente, percurso tela a tela com a pergunta de cada tela, pontos a confirmar, fechamento | Antes da reunião | `python3 -I scripts/gerar_previas.py roteiro proposta.json` |
| `[Requisitos] {projeto}.md`: perfis, jornadas e dados, regras, integrações, segurança, requisitos não funcionais, suposições separadas dos fatos | Antes (para validar) e depois | `python3 -I scripts/gerar_previas.py requisitos proposta.json` |
| `[Estrutura da proposta] {projeto}.md`: 13 slides do playbook ligados ao markdown, premissas do checklist e rota | Junto do protótipo | `python3 -I scripts/gerar_previas.py proposta proposta.json` |
| `[Registro Pipefy] {projeto}.md` (opcional): os 7 campos do playbook | Depois do Diagnóstico | `python3 -I scripts/gerar_previas.py pipefy proposta.json` |
| `[Calibração] {projeto}.md`: estimativa da skill × coordenador × real | Depois da entrega | `python3 -I scripts/gerar_previas.py calibracao proposta.json` |
| `[Registro de mudanças] {projeto}.md`: antes × depois (faixa, semáforo e checklist, jornadas, regras, módulos, roadmap, perfis, telas) | Depois, com o JSON atualizado | `python3 -I scripts/gerar_previas.py mudancas antes.json depois.json` |

## Fluxo depois da reunião

1. Pedir ao gerente a **nova transcrição ou as notas** do aprofundamento.
2. Atualizar o JSON (só com o que o cliente disse; falas literais na ficha) e rodar `calcular_faixa.py` / `gerar_md.py` de novo.
3. Gerar o registro de mudanças e entregar ao gerente com a pergunta: "Estas mudanças têm origem na reunião?". Mudança sem origem volta como pergunta.
4. Atualizar o protótipo se jornadas ou telas mudaram (`gerar_prototipo.py`).

A revisão de como a reunião foi conduzida é da skill `revisar-diagnostico` (modo Aprofundamento, uso privado).

## Limites

- Formato provisório: nenhuma outra skill lê estes arquivos (não fazem parte do contrato v1 do `.md` principal).
- A comparação de preço não está no registro de mudanças: rodar `gerar_md.py` nas duas versões.
