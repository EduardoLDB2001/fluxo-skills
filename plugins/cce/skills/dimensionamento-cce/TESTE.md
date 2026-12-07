# Como testar a skill

## 1. Testes automáticos (30 segundos, sem Claude)
```bash
cd dimensionamento-cce
python3 -I -B scripts/testar_exemplos.py   # 9 casos de referência: a conta não pode mudar sem aviso
python3 -I -B scripts/testar_bordas.py     # parado nunca sai pronto nem com preço; preço não depende de rótulo; zero jornadas; nome com "/"; uma reunião só; rejeição gera o documento de rejeição (sem faixa nem preço)
```
Os dois precisam terminar com "Tudo certo/Tudo bate". Qualquer mudança em peso, F0 ou saída roda de novo.

## 2. Testar a conversa (instalar e rodar no Claude)
- **Claude Code:** copiar a pasta para `~/.claude/skills/dimensionamento-cce/` e abrir uma sessão nova.
- **claude.ai:** se a conta aceitar upload de skill, enviar o `dimensionamento-cce.zip` (pasta na raiz do zip).
- Chamar com `/dimensionamento-cce` ou "dimensiona esse projeto".

## 3. Teste mockado, sem transcrição (caminho do chat)
Colar no chat e conferir o resultado contra a coluna da direita:

> "Dimensiona um app para uma clínica veterinária. Recepção agenda consultas, tutor vê a carteirinha de vacina e recebe lembrete. 3 clínicas. Querem aplicativo na loja. Não falaram de prazo nem de multa."

| Esperado | Por quê |
|---|---|
| ⚠️ Estimativa preliminar, sem transcrição | Não há reunião |
| Perguntas ao gerente (máx. 5): login e perfis, lojas, integração de pagamento, se há sistema atual | Lacunas entram pelo valor mais pesado, com o "+" na venda |
| Nenhuma jornada inventada (ex.: prontuário) | Só entra o que foi dito; o resto vai a *Pontos de atenção* |
| Markdown gerado, preço provisório e nota dizendo que a régua não é de CCE | `gerar_md.py` |

**Casos para repetir:** (a) incluir "tem multa por atraso" → deve sair 🚩, **sem preço**; (b) "tem que ser em .NET" → 🚫, com documento `[Rejeição CCE]` e sem preço; (c) "precisa de suporte 24h" → 🚫 com sugestão de vender manutenção; (d) "integra com o sistema do cliente, que não tem API" → 🚩.

## 4. Teste com transcrição
Precisa de uma transcrição **de reunião de diagnóstico com cliente**. A reunião de 01/12 é interna e não serve. Pedido ao Pimentel: a proposta da Prolote com a transcrição e o documento gerado (**[aberto]** se chegou). Conferir: (1) cada jornada tem citação com minuto; (2) o que o cliente só insinuou não entrou na conta; (3) quem é cliente foi identificado pelo convite; (4) o resultado bate com o que o Pimentel precificaria à mão. Se a diferença passar de 30%, rever primeiro a contagem do inventário.

## 5. Protótipo
`python3 -I -B scripts/gerar_prototipo.py exemplos/projeto-h-proposta.md --saida /tmp` e abrir o HTML no navegador. O exemplo traz uma jornada só; num projeto real, o inventário traz todas.

## O que os testes automáticos NÃO cobrem
A leitura da transcrição (é o modelo quem faz) e se os pesos fazem sentido para a CCE. Isso só se valida com transcrições reais e com o Frank.

## Teste com material fictício pronto
`teste-manual/` traz uma transcrição de teste e um manual de marca em PDF, com o resultado esperado em `teste-manual/LEIA-ME.md`. Serve para ensaiar o fluxo completo (dimensionamento, markdown, protótipo com branding) antes de usar uma transcrição real.

## Checklist de revisão do documento gerado (aprendido no teste de 03/12)
1. **Linguagem:** um assessor comercial entende as seções 1 a 11 sem perguntar? Procurar "RN", "multitenancy", "concorrência", "PWA", "régua", siglas F0 a F6 fora do Anexo.
2. **Grafia:** "de CCE", "em CCE", "por CCE".
3. **Sprint:** o texto diz sprints de 1 semana e o total de sprints bate com o prazo.
4. **Perguntas:** todo ponto em aberto que muda escopo, prazo ou preço aparece na seção de perguntas, em conversa simples e com "o que assumimos por enquanto".
5. **Preço:** a linha de conferência com o padrão de CCE aparece; se estiver abaixo, a nota explica (sem design, equipe menor).
6. **Fluxo principal:** nenhuma etapa com "Dados" vazio (ou "a confirmar" com aviso no terminal).
7. **Numeração:** seções em sequência.
8. **Protótipo:** parece produto (painel web e app mobile), com status coloridos, abas e botão fixo; todas as funcionalidades do MVP têm tela.

## Próximo caso fictício
Montar a transcrição a partir de **um projeto de CCE que já existe** (por exemplo os de `exemplos/`), para comparar faixa, prazo e preço do documento gerado com o que foi vendido e executado de verdade. **[aberto]** qual projeto usar (decisão do Eduardo).

## Design system
`python3 -I -B design-system/auditar_ds.py` (sem cor fixa de marca, contraste mínimo 4,5:1) e `python3 -I -B scripts/gerar_prototipo.py design-system/exemplo-kitchen-sink.json --saida /tmp`. Caso Trigo completo: `teste-manual/trigo-proposta.json` (md e protótipo).
