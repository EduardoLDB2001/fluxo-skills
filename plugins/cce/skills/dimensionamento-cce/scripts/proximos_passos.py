"""Próximos passos depois de cada dimensionamento.

A skill NUNCA encerra a resposta sem guiar o usuário: mostra as opções que fazem sentido para o estado atual e PERGUNTA o que ele quer
fazer agora. Este módulo decide as opções (no máximo 4, a recomendada primeiro); o SKILL.md diz como perguntar.
Estados considerados: rejeitado, parado, perguntas ao cliente em aberto, protótipo já gerado ou não, cortes disponíveis, status.
"""


def contar_perguntas(d):
    dim = d.get("dimensionamento", {})
    linhas = [x for x in dim.get("lacunas", [])]
    n = len(linhas)
    perguntas = {x[2] for x in linhas if len(x) > 2}
    for a in d.get("pontos_abertos", []):
        if isinstance(a, dict) and a.get("muda_escopo") and a.get("pergunta") and a["pergunta"] not in perguntas:
            n += 1
    return n


def rejeitado(motivo_sla=False):
    ops = [
        {"id": "ler_rejeicao", "rotulo": "Revisar o documento de rejeição", "detalhe": "Conferir o critério, a citação do cliente e a mensagem ao revisor de CCE.", "recomendado": True},
        {"id": "texto_cliente", "rotulo": "Ajustar o texto para o cliente", "detalhe": "Rascunho de resposta ao cliente, em linguagem simples."},
    ]
    if motivo_sla:
        ops.append({"id": "manutencao", "rotulo": "Montar o caminho de manutenção", "detalhe": "Sustentação ou SLA se vende como manutenção, fora do projeto."})
    ops.append({"id": "refazer", "rotulo": "Refazer o dimensionamento", "detalhe": "Se o cliente mudar a exigência que causou a rejeição."})
    return ops[:4]


def passos(d, status, tem_prototipo=False, cortes=False, seg=None):
    """Lista de opções (máx. 4), recomendada primeiro."""
    n = contar_perguntas(d)
    ops = []
    if n:
        ops.append({"id": "respostas", "rotulo": f"Registrar as respostas do cliente ({n} pergunta{'s' if n > 1 else ''})",
                    "detalhe": "Cole as respostas; eu recalculo prazo e preço e mostro o que mudou.", "recomendado": True})
    if status != "parado":
        if tem_prototipo:
            ops.append({"id": "revisar_proto", "rotulo": "Revisar o protótipo", "detalhe": "Ajustar telas, textos e a camada Como funciona."})
        else:
            ops.append({"id": "prototipo", "rotulo": "Gerar o protótipo", "detalhe": "Preciso do site ou do PDF de marca do cliente; sem isso sai na paleta neutra. A estrutura da proposta sai junto."})
    if cortes:
        ops.append({"id": "cortes", "rotulo": "Ajustar o escopo com os cortes", "detalhe": "Ver quanto prazo cada corte economiza e recalcular."})
    if status in ("atencao", "parado"):
        ops.append({"id": "revisor", "rotulo": "Preparar o envio ao revisor de CCE", "detalhe": "Mensagem pronta para colar, com os pontos de atenção."})
    else:
        ops.append({"id": "proposta", "rotulo": "Levar para a proposta", "detalhe": "O markdown já alimenta a skill de proposta."})
    if seg and seg.get("reuniao_extra"):
        for o in ops:
            o.pop("recomendado", None)
        pontas = "; ".join(c["rotulo"] for c in seg["criterios"] if c["cor"] != "verde")[:120]
        ops.insert(0, {"id": "reuniao_extra", "rotulo": f"Marcar mais uma conversa antes do protótipo ({seg['verdes']} verdes, {len(seg['vermelhos'])} vermelhos)",
                       "detalhe": f"Critérios a fechar: {pontas}. Eu preparo as perguntas da conversa.", "recomendado": True})
    if seg and seg.get("decisao") == "avancar_prototipo" and status != "parado":
        for o in ops:
            if o["id"] in ("prototipo", "proposta"):
                o["detalhe"] += " O protótipo e a estrutura da proposta saem juntos: se o cliente gostar do protótipo, a proposta já está pronta."
    if seg and seg.get("decisao") == "encerrar_porta_aberta":
        ops.insert(0, {"id": "encerrar", "rotulo": "Encerrar de forma consultiva, com a porta aberta", "detalhe": "Eu escrevo a mensagem e o motivo; o registro no Pipefy é opcional e eu preencho os 7 campos.", "recomendado": True})
        for o in ops[1:]:
            o.pop("recomendado", None)
    if seg and seg.get("sugestao_pro") and len(ops) < 4:
        ops.append({"id": "discovery_pro", "rotulo": "Considerar um discovery de validação com PRO (sugestão, a confirmar)",
                    "detalhe": "Só se fizer sentido: validar se o público pagaria pela solução. Nunca é obrigatório."})
    if not any(o.get("recomendado") for o in ops):
        ops[0]["recomendado"] = True
    return ops[:4]


def texto(ops):
    """Bloco para o terminal e para o chat."""
    linhas = ["PRÓXIMOS PASSOS (mostrar no chat e perguntar ao usuário qual seguir; não executar nenhum antes da resposta):"]
    for i, o in enumerate(ops, 1):
        linhas.append(f"  {i}. {o['rotulo']}{' (recomendado)' if o.get('recomendado') else ''}: {o['detalhe']}")
    return "\n".join(linhas)
