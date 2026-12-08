"""Checklist técnico (10 temas) pré-preenchido a partir do que o JSON já diz.

Cada tema vira uma linha: ✅ confirmado (override no JSON), 🟡 citado (o JSON menciona; faltam detalhes), ⚪ em aberto (ninguém falou)
ou ➖ não se aplica (override). Todo item sem resposta vira premissa escrita na proposta. Nada é inventado: o estado vem de campos da
entrada, de módulos críticos, regras e segurança, ou de `checklist_tecnico` (override manual) no JSON.
Playbook comercial de CCE, seção 06. Os temas e o texto do que confirmar são do playbook; o mapeamento dos campos é desta skill.
"""
import json
import re
import unicodedata

TEMAS = [
    ("acesso", "Autenticação e controle de acesso", "Modelo de autenticação (login próprio, SSO ou social); perfis e permissões por tela, ação e registro",
     "Cada perfil a mais multiplica telas e testes."),
    ("integracoes", "Integrações externas", "Sistemas e APIs a integrar; há documentação?; tempo real ou em lote?",
     "Maior fonte de atraso: pesquisar antes da reunião."),
    ("pagamentos", "Pagamentos e transações", "Gateway pronto ou lógica própria (split, conciliação, estorno); requisitos fiscais (nota, boleto, recorrência)",
     "Lógica própria pode dobrar o esforço do módulo."),
    ("dados", "Dados e persistência", "Volume de dados; banco existente ou novo (migração?); histórico e auditoria; LGPD",
     "Migração de dados legados costuma ser subestimada."),
    ("infra", "Infraestrutura e hospedagem", "Nuvem do cliente, da Fluxo ou on-premise; homologação e produção; SLA e disponibilidade",
     "Define o custo mensal do cliente e quem mantém."),
    ("performance", "Performance e escalabilidade", "Usuários simultâneos; picos de uso; cache, filas ou processamento assíncrono",
     "Muda a arquitetura, não só o servidor."),
    ("notificacoes", "Notificações e comunicação", "Canais: e-mail, SMS, push, WhatsApp",
     "WhatsApp e SMS têm custo por mensagem."),
    ("frontend", "Front-end e compatibilidade", "Mobile-first ou só desktop; navegadores ou dispositivos antigos; app nativo, web ou PWA",
     "Nativo versus web é a decisão que mais pesa no prazo."),
    ("seguranca", "Segurança", "Logs de auditoria e rastreabilidade de ações",
     "Pedido comum em gestão interna; precisa estar no escopo."),
    ("documentos", "Importação e exportação de documentos", "Formatos (PDF, Excel, CSV, imagem, Word); extração estruturada ou só upload",
     "Extração estruturada pode exigir IA ou OCR."),
]
ICONE = {"confirmado": "✅ confirmado", "citado": "🟡 citado", "aberto": "⚪ em aberto", "nao_se_aplica": "➖ não se aplica"}


def _fold(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def _corpus(d):
    partes = [json.dumps(d.get(k, ""), ensure_ascii=False) for k in ("modulos_criticos", "regras", "seguranca", "fluxo", "roadmap", "perfis", "visao_geral")]
    return _fold(" ".join(partes))


def montar(d, entrada):
    """Lista de {chave, tema, confirmar, por_que, status, nota, lacuna_pontual}. `checklist_tecnico` no JSON sobrescreve cada tema."""
    txt = _corpus(d)
    ov = d.get("checklist_tecnico") or {}
    tem = lambda *p: any(re.search(x, txt) for x in p)  # noqa: E731
    integr = entrada.get("integracoes") or []
    linhas = []
    for chave, tema, confirmar, por_que in TEMAS:
        status, nota, pontual = "aberto", "", False
        if chave == "acesso" and entrada.get("niveis_acesso"):
            status, nota = "citado", f"perfis: {entrada['niveis_acesso']}; multiempresa: {entrada.get('multitenancy', 'a confirmar')}. Falta: modelo de login."
        elif chave == "integracoes":
            if integr:
                sem_doc = [i for i in integr if i in ("uni_sem_doc", "bi_sem_doc")]
                status, nota, pontual = "citado", f"{len(integr)} integração(ões) citada(s)" + ("; sem documentação do outro sistema" if sem_doc else "; confirmar documentação") + ".", bool(sem_doc)
            else:
                nota = "Nenhuma integração citada nas reuniões; confirmar com o cliente."
        elif chave == "pagamentos" and tem(r"pagament|\bpix\b|boleto|cartao|gateway|cobranc"):
            status, nota = "citado", "Há pagamento no escopo; falta confirmar gateway, requisitos fiscais e recorrência."
        elif chave == "dados" and (entrada.get("dependencia_dados") or tem(r"planilha|migra|importa|historico")):
            status, nota = "citado", "Dados existentes ou histórico citados" + ("; volume alto" if entrada.get("volume_alto") else "") + ". Falta: volume e banco atual."
        elif chave == "infra" and (entrada.get("deploy_infra_cliente") or entrada.get("lojas") not in (None, "nao")):
            status, nota = "citado", "Infra do cliente ou lojas citadas; confirmar acesso, ambientes e SLA."
        elif chave == "performance" and (entrada.get("volume_alto") or entrada.get("offline") not in (None, "nao")):
            status, nota = "citado", "Volume alto ou uso offline citado; confirmar usuários simultâneos e picos."
        elif chave == "notificacoes" and tem(r"whatsapp|\bsms\b|e-mail|email|push|notifica|aviso"):
            status, nota = "citado", "Avisos citados; confirmar canais e custo por mensagem."
        elif chave == "frontend" and (entrada.get("formatos") or entrada.get("lojas")):
            status, nota = "citado", f"Formato: {', '.join(entrada.get('formatos') or ['a confirmar'])}; lojas: {entrada.get('lojas', 'a confirmar')}."
        elif chave == "seguranca" and (d.get("seguranca") or entrada.get("rn_critica")):
            status, nota = "citado", "Há pedido de histórico ou rastreabilidade; confirmar se entra no escopo."
        elif chave == "documentos" and tem(r"pdf|excel|csv|planilha|ocr|importar|exportar|anexo|foto"):
            status, nota = "citado", "Arquivos ou fotos citados; confirmar formatos e se há extração estruturada."
        o = ov.get(chave) or {}
        if o.get("status") in ICONE:
            status = o["status"]
        if o.get("nota"):
            nota = o["nota"]
        if "lacuna_pontual" in o:
            pontual = bool(o["lacuna_pontual"])
        linhas.append({"chave": chave, "tema": tema, "confirmar": confirmar, "por_que": por_que, "status": status,
                       "nota": nota, "lacuna_pontual": pontual})
    return linhas


def premissas(linhas):
    """Itens sem resposta viram premissa escrita na proposta."""
    return [f"{l['tema']}: {l['confirmar'].split(';')[0].lower()} ainda não confirmado; será premissa da proposta." for l in linhas if l["status"] in ("aberto", "citado")]
