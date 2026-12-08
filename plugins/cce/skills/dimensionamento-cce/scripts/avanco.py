"""Decisão de avanço (semáforo do playbook comercial), rota A/B/C e checklist técnico.

Substitui o score 0-100 (removido em 08/12/2026: o playbook já define o scorecard). Regras, do playbook (seção 03):
  - 4 ou 5 verdes e nenhum vermelho: avançar para o protótipo;
  - vermelho em Decisão ou em Investimento: mais uma conversa curta (com o decisor ou para alinhar orçamento);
  - 2 ou mais vermelhos: encerrar de forma consultiva, com a porta aberta, e registrar o motivo.
Casos que o playbook não cobre (1 vermelho em outro critério; sem vermelho e com 3 verdes ou menos) viram "mais uma conversa" [inferido] e a
saída avisa. "Não discutido" conta como amarelo (decisão de Eduardo, 08/12). Nada aqui muda a faixa da régua nem o preço.
"""
import checklist
import qualificacao

ROTA_NOME = {"A": "Proposta de desenvolvimento", "B": "Desenvolvimento com prova técnica", "C": "Análise de Requisitos (descoberta)"}
ROTA_DESC = {
    "A": "Escopo validado no protótipo, integrações conhecidas e checklist sem lacunas críticas. O detalhamento de requisitos é a primeira etapa do projeto.",
    "B": "Escopo claro com uma lacuna técnica pontual. Desenvolvimento com uma fase inicial curta de prova técnica e buffer explícito no cronograma (duração a definir com o revisor de CCE).",
    "C": "Incerteza alta do cliente: produto novo sem validação ou processo interno ainda indefinido. AR (ou discovery consultivo) antes do desenvolvimento.",
}
AVISO_ROTA = "Direção em construção (playbook): o novo modelo da AR será fechado com a estrutura de inovação da Fluxo. Usar como critério de conversa entre gerente e coordenador, não como regra fechada."


def pontas_soltas(d, entrada, r, nomes_lacunas=None):
    """Lista de texto do que tira segurança do dimensionamento (sem pontos)."""
    out = []
    if len(d.get("cabecalho", {}).get("transcricoes", [])) < 2:
        out.append("Só houve uma reunião com o cliente: o escopo ainda não foi validado por ele.")
    if entrada.get("demanda_pouco_detalhada"):
        out.append("A demanda está pouco detalhada: prazo e escopo podem mudar quando ela for detalhada.")
    lac = list(r.get("lacunas_na_conta", []))
    if lac:
        out.append("Entrou na conta com o valor mais pesado, por falta de resposta do cliente: " + ", ".join((nomes_lacunas or {}).get(k, k) for k in lac) + ".")
    ac = (r.get("a_confirmar") or {}).get("jornadas", 0)
    if ac:
        out.append(f"{ac} {'jornada sem citação' if ac == 1 else 'jornadas sem citação'} do cliente ficou fora da conta e pode somar prazo.")
    sem_doc = [i for i in entrada.get("integracoes", []) if i in ("uni_sem_doc", "bi_sem_doc")]
    if sem_doc:
        out.append(f"{len(sem_doc)} {'integração' if len(sem_doc) == 1 else 'integrações'} sem documentação do outro sistema.")
    if entrada.get("atipico"):
        out.append("Projeto atípico, sem sistema de referência para comparar.")
    if r.get("paradas"):
        out.append(f"{len(r['paradas'])} {'critério de parada' if len(r['paradas']) == 1 else 'critérios de parada'} no F0: precisa do revisor antes de vender.")
    perguntas = [a for a in d.get("pontos_abertos", []) if isinstance(a, dict) and a.get("muda_escopo")]
    if perguntas:
        out.append(f"{len(perguntas)} {'pergunta' if len(perguntas) == 1 else 'perguntas'} ao cliente que {'muda' if len(perguntas) == 1 else 'mudam'} escopo, prazo ou preço.")
    return out


def escolher_rota(d, entrada, linhas_checklist):
    q = d.get("qualificacao") or {}
    inov = d.get("perfil_projeto") == "inovacao" and not q.get("demanda_validada")
    indefinido = q.get("processo_definido") is False
    pontuais = [l["tema"] for l in linhas_checklist if l["lacuna_pontual"]]
    abertos = [l["tema"] for l in linhas_checklist if l["status"] == "aberto"]
    if inov or indefinido:
        codigo = "C"
        motivos = (["produto novo sem demanda validada"] if inov else []) + (["processo interno ainda não definido"] if indefinido else [])
    elif pontuais:
        codigo, motivos = "B", [f"lacuna técnica pontual: {t}" for t in pontuais]
    else:
        codigo, motivos = "A", ["sem lacuna técnica pontual nem incerteza alta do cliente apontadas até aqui"]
    provisoria = codigo == "A" and bool(abertos)
    return {"codigo": codigo, "nome": ROTA_NOME[codigo], "descricao": ROTA_DESC[codigo], "motivos": motivos,
            "provisoria": True, "itens_abertos": abertos, "aviso": AVISO_ROTA,
            "nota": ("Rota A só vale depois do Aprofundamento: " + str(len(abertos)) + " tema(s) do checklist técnico ainda em aberto.") if provisoria else
                    "A rota final é decidida no fim do Aprofundamento, pelo gerente e pelo coordenador."}


def calcular(d, entrada, r, status, venda=None, nomes_lacunas=None):
    criterios = qualificacao.avaliar(d)
    pre = qualificacao.preenchida(d)
    cor = {c["chave"]: c["cor"] for c in criterios}
    verdes = sum(1 for v in cor.values() if v == "verde")
    vermelhos = [c["rotulo"] for c in criterios if c["cor"] == "vermelho"]
    nao_coberta = False
    if status == "rejeitado":
        decisao, motivo = "encerrar", "Rejeitado no F0."
    elif status == "parado":
        decisao, motivo = "consultar_revisor", "Parado em critério de parada do F0."
    elif not pre:
        decisao, motivo = "completar_ficha", "A ficha de qualificação não foi preenchida."
    elif len(vermelhos) >= 2:
        decisao, motivo = "encerrar_porta_aberta", f"{len(vermelhos)} vermelhos: {', '.join(vermelhos)}."
    elif cor["decisores"] == "vermelho" or cor["orcamento"] == "vermelho":
        decisao = "conversa_decisor" if cor["decisores"] == "vermelho" else "conversa_orcamento"
        motivo = "Vermelho em " + ("Decisão" if cor["decisores"] == "vermelho" else "Investimento") + "."
    elif not vermelhos and verdes >= 4:
        decisao, motivo = "avancar_prototipo", f"{verdes} verdes e nenhum vermelho."
    else:
        decisao = "nova_conversa"
        nao_coberta = True
        motivo = (f"{len(vermelhos)} vermelho em " + vermelhos[0] if vermelhos else f"só {verdes} verdes") + " (caso que o playbook não cobre)."
    perguntas = [c["pergunta"] for c in criterios if c["cor"] != "verde"] if pre else []
    perguntas += [f"Confirmar: {(nomes_lacunas or {}).get(k, k)}." for k in r.get("lacunas_na_conta", [])]
    linhas = checklist.montar(d, entrada)
    perfil_inovacao = d.get("perfil_projeto") == "inovacao"
    validada = bool((d.get("qualificacao") or {}).get("demanda_validada"))
    return {
        "criterios": criterios, "verdes": verdes, "vermelhos": vermelhos, "amarelos": sum(1 for v in cor.values() if v == "amarelo"),
        "decisao": decisao, "motivo": motivo, "regra_nao_coberta": nao_coberta,
        "reuniao_extra": decisao in ("conversa_decisor", "conversa_orcamento", "nova_conversa"),
        "pontas_soltas": pontas_soltas(d, entrada, r, nomes_lacunas),
        "perguntas_reuniao": perguntas,
        "checklist": linhas, "premissas": checklist.premissas(linhas),
        "rota": escolher_rota(d, entrada, linhas),
        "sugestao_pro": bool(perfil_inovacao and not validada),
    }
