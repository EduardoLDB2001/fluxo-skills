# Protótipo

Protótipo de **alta fidelidade**, gerado do dimensionamento para a reunião de proposta (decisão de 01/12/2026, Augusto: alta fidelidade nas propostas para aumentar a conversão). Ponderação do Eduardo, **[aberto]**: design avançado desvia a atenção para o visual e exige design system. Decisões de 02/12 (Eduardo): só alta fidelidade, sem modo guiado e sem mapa de funcionalidades; o protótipo é **navegável, com todas as features, clicável, com várias telas, como se fosse o sistema**.

## Procedimento da skill
1. **Só gerar com `dimensionamento.inventario`.** O script para sem ele.
2. **Pedir ao gerente a referência de branding do cliente** (uma pergunta só): site, PDF de identidade visual ou apresentação. Sem resposta, gerar na paleta neutra; o HTML avisa no topo.
3. **Extrair o branding:**
   - **Site:** abrir com WebFetch ou navegador (o shell nem sempre alcança a internet) e anotar `theme-color`, variáveis CSS de marca, cores mais usadas e `font-family`. Se salvar o HTML ou CSS em arquivo, `python scripts/extrair_branding.py arquivo.html --nome "Cliente" > branding.json` faz essa leitura. Se o site bloquear, dizer isso e pedir capturas de tela ou o PDF.
   - **PDF:** `python scripts/extrair_branding.py arquivo.pdf --nome "Cliente"` (precisa de poppler e Pillow; lê cores, não fonte).
   - É leitura automática: mostrar as cores escolhidas e as candidatas ao gerente e confirmar antes de usar. Não inventar logo, cor nem fonte.
4. **Gerar:** `python scripts/gerar_prototipo.py proposta.json --saida <pasta> --branding branding.json`
5. Entregar o HTML dizendo que é **rascunho para validar jornadas**, não design final.

> **O visual vem da sub skill `design-system/`** (ver `design-system/DESIGN-SYSTEM.md`): variáveis de marca, tema claro e escuro, painel web e app mobile, catálogo de blocos e ícones. Este arquivo cobre o fluxo; o catálogo completo de blocos está lá.

## O que o HTML tem
Um protótipo **navegável, com cara de produto**, não de slide (feedback de 03/12): tela de login com a marca e escolha de perfil; **painel web** (menu lateral com ícones, barra superior, cartões de indicadores, tabelas com status coloridos, quadro kanban) e **app mobile** (moldura de celular no desktop e tela cheia no celular, barra do app com voltar, abas embaixo, listas com miniatura, indicador de etapas e botão principal fixo). Um perfil que tem telas de app e de painel ganha o seletor **Web / Mobile** no topo. Cobre **todas as funcionalidades do escopo** (as do MVP).

**Sistema visual.** Cor primária e secundária vêm do branding; o texto sobre cada cor é escolhido pelo contraste; tons claros são derivados da primária. Fonte da marca com Inter de reserva. Status ("Pago", "Em preparo", "Cancelado") viram etiquetas verde, âmbar e vermelha sozinhos. Ícones do menu saem de palavras do título da tela (pedido, carrinho, cardápio, pagamento, agenda, relatório…) ou do campo `icone`.

**Como as telas nascem.** O ideal é a skill escrever `prototipo_briefing.telas` com **dados realistas** (nomes, valores, datas do negócio do cliente), uma tela por funcionalidade e os botões apontando para a tela seguinte. Marcar `plataforma: "app"` para o que o cliente final usa no celular e deixar o painel para quem opera (atendente, gestor). Com `telas`, **só elas entram**: conferir que cobrem todas as funcionalidades do MVP. Sem `telas`, o script faz um **rascunho automático** (genérico: revisar antes de mostrar ao cliente).

**Regras de qualidade ao escrever as telas** (para não parecer slide):
- Telas de app têm um objetivo só e um botão principal; no painel, comece por 3 ou 4 indicadores (`cartoes`) e depois tabela ou kanban.
- Usar `lista`, `tabela` com coluna de status e `kanban` em vez de texto corrido; `texto` só para avisos curtos.
- Valores, nomes e status do negócio real do cliente; nada de "Item 1", "Lorem".
- Fluxos de compra ou agendamento: usar `passo`/`de` para o indicador de etapas.
- **Sem imagens do cliente, adicionar imagens fictícias de acordo com o contexto** (`imagem: {tema, busca}` em cada item de catálogo, banner e miniatura; fotos da web por padrão, ver DESIGN-SYSTEM). Nunca caixa cinza nem ícone no lugar de foto; avisar o gerente que são ilustrativas e pedir as reais. Detalhe em `design-system/DESIGN-SYSTEM.md`.
- **Anti-slop:** rodar `design-system/auditar_conteudo.py` e corrigir (preço redondo, nome genérico, clichê de marketing, emoji, lista toda com o mesmo status). Regras completas em `design-system/DESIGN-SYSTEM.md`.
- **Revisor:** o gerador roda `scripts/revisar_prototipo.py` (clica em tudo, em todos os perfis); reprovado não se entrega. No chat, "testado clicando" só com `REVISOR: aprovado` e número de cliques.
- **Regras de UX** (`design-system/DESIGN-SYSTEM.md`): botão de voltar em toda tela (até nas raízes e folhas); sino leva a Notificações; gráficos e indicadores reagem ao filtro; toggles claros no escuro; todo botão leva a algum lugar (sem tela, vai para "Em construção"); seções responsivas; filtro quando a tela mistura categorias (lojas, unidades).
- **Camada "Como funciona" em todo protótipo:** escrever `explicacao` em cada tela e `nota` nos blocos e botões (o que acontece ao clicar, de onde vem a informação, permissões, o que não pode). O que faltar sai inferido e marcado "a confirmar".

Esquema de `telas` (cada bloco é opcional):
```json
"prototipo_briefing": {"branding": {...}, "telas": [
  {"id": "agendar", "titulo": "Agendar consulta", "perfis": ["Tutor"], "plataforma": "app",
   "blocos": [
     {"tipo": "cartoes", "itens": [{"titulo": "Próxima consulta", "valor": "Rex, sex 14:30", "detalhe": "Clínica Centro", "destino": "agendar"}]},
     {"tipo": "formulario", "campos": [{"rotulo": "Serviço", "tipo": "select", "opcoes": ["Consulta", "Vacina", "Banho"]},
                                         {"rotulo": "Horário", "tipo": "hora"}],
      "acoes": [{"rotulo": "Confirmar", "primaria": true, "destino": "pagamento", "mensagem": "Horário reservado"}]},
     {"tipo": "lista", "itens": [{"titulo": "Rex", "detalhe": "Vacina · sex 14:30", "status": "Confirmado", "valor": "R$ 90", "destino": "pagamento"}]},
     {"tipo": "kanban", "colunas": [{"titulo": "Novo", "itens": [{"titulo": "#1043 Maria", "detalhe": "2 itens", "status": "Novo"}]}]},
     {"tipo": "tabela", "colunas": ["Pet", "Serviço", "Quando"], "linhas": [["Rex", "Vacina", "sex 14:30"]], "destino_linha": "pagamento"},
     {"tipo": "resultado", "titulo": "Resumo", "linhas": [["Total", "R$ 90"]]}]}]}
```
Opcionais na tela: `passo` e `de` (indicador de etapas) e `icone`. Tipos de campo: `texto`, `numero`, `data`, `hora`, `select`, `textarea`, `checkbox`.

## Limites
- Dados fictícios e nenhuma regra de negócio executa (nem cálculo, nem validação real): é para validar telas, fluxo e escopo com o cliente, não para testar o sistema.
- Telas do rascunho automático são genéricas; a qualidade vem do `telas` escrito pela skill.
- A extração de branding não lê fonte de PDF e pode errar em sites que carregam o estilo por JavaScript.
