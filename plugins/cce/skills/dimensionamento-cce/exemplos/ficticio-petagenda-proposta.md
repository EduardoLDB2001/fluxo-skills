# Proposta Técnica modelo — PetAgenda (fictício)

Modelo completo da entrada do `scripts/gerar_proposta.py`: as 15 seções do template e o bloco `dimensionamento`. Copiar a estrutura para um projeto novo. Ficha do caso: [ficticio-petagenda.md](ficticio-petagenda.md).

Gerar o PDF: `python ../scripts/gerar_proposta.py ficticio-petagenda-proposta.md --saida <pasta>`. O script usa o primeiro bloco `json` deste arquivo.

```json
{
  "projeto": "PetAgenda (exemplo fictício)",
  "status": "pronto",
  "cabecalho": {
    "cliente_projeto": "PetAgenda · Agenda e carteirinha de vacina para rede de clínicas veterinárias",
    "responsavel_comercial": "",
    "data_envio": "",
    "transcricoes": [
      {
        "call": "diagnóstico",
        "data": "05/03",
        "link": "gravação no transcrição"
      },
      {
        "call": "apresentação do protótipo",
        "data": "12/03",
        "link": "gravação no transcrição"
      }
    ],
    "prototipo_link": "link do protótipo validado com o cliente"
  },
  "problema": {
    "dor": "A rede de 3 clínicas agenda consultas por telefone e controla vacinas em fichas de papel.",
    "problemas": [
      "Agendamento por telefone ocupa a recepção e gera conflito de horário.",
      "Tutores esquecem a próxima dose de vacina porque não há lembrete.",
      "Pagamento só no balcão, sem cobrança antecipada."
    ]
  },
  "visao_geral": {
    "tipo": "App mobile nativo para tutores (App Store e Play Store) + painel web para as clínicas.",
    "publico": "Tutores de pets e as equipes de recepção e veterinária da rede.",
    "proposta_valor": "O tutor agenda, paga e acompanha as vacinas pelo app; a clínica gerencia a agenda num painel.",
    "principios": [
      "Cada clínica vê só os próprios dados, com as mesmas regras para todas."
    ]
  },
  "entidades": {
    "centrais": "Agendamento, Pagamento, Pet, Vacina, Atendimento.",
    "apoio": "Tutor, Clínica, Usuário da clínica (recepção, veterinário, admin), Lembrete."
  },
  "perfis": {
    "tabela": [
      [
        "Tutor",
        "Agenda, paga e vê a carteirinha de vacina do pet.",
        "Só o app; vê só os próprios pets."
      ],
      [
        "Recepção",
        "Gerencia a agenda da sua clínica.",
        "Só o painel; dados da própria clínica."
      ],
      [
        "Veterinário",
        "Registra atendimento e vacina.",
        "Só o painel; dados da própria clínica."
      ],
      [
        "Admin da rede",
        "Cadastra clínicas e usuários.",
        "Painel; vê as 3 clínicas."
      ]
    ],
    "matriz_permissoes": "Sem matriz por ação: as permissões são as dos 4 perfis acima."
  },
  "fluxo": [
    {
      "etapa": "Tutor escolhe clínica, serviço e horário no app.",
      "quem": "Tutor (app)",
      "dados": "Entra: pet, serviço, horário. Sai: agendamento pendente.",
      "validacoes": "Horário livre na agenda da clínica."
    },
    {
      "etapa": "Tutor paga pelo Mercado Pago e o agendamento é confirmado.",
      "quem": "Tutor / Mercado Pago",
      "dados": "Sai: cobrança. Entra: confirmação de pagamento.",
      "validacoes": "Confirmação recebida do gateway."
    },
    {
      "etapa": "Veterinário registra o atendimento e a vacina aplicada.",
      "quem": "Veterinário (painel)",
      "dados": "Entra: atendimento, vacina, próxima dose.",
      "validacoes": "Só pets da própria clínica."
    },
    {
      "etapa": "Na data da próxima dose, o sistema envia lembrete por push.",
      "quem": "Sistema (rotina agendada)",
      "dados": "Sai: notificação push.",
      "validacoes": "Disparo por agendamento diário."
    }
  ],
  "regras": [
    [
      "Cada clínica vê só os próprios dados",
      "Separação dos dados da rede sem regras diferentes por clínica."
    ],
    [
      "Agendamento só é confirmado com pagamento aprovado",
      "Nenhum horário bloqueado sem pagamento."
    ],
    [
      "Lembrete disparado na data da próxima dose",
      "Tutor avisado sem ação manual da clínica."
    ]
  ],
  "arquitetura": [
    [
      "Frontend",
      "App mobile nativo do tutor e painel web das clínicas."
    ],
    [
      "Backend",
      "API central com rotina agendada para os lembretes."
    ],
    [
      "Banco de dados",
      "Banco central com dados separados por clínica."
    ],
    [
      "Autenticação",
      "E-mail e senha, com perfil e clínica identificados no login."
    ],
    [
      "Integrações externas",
      "Mercado Pago (cobrança e confirmação) e push no app."
    ]
  ],
  "seguranca": [
    [
      "Tipos de dado",
      "Dados pessoais dos tutores (nome, contato) e dados dos pets. LGPD aplicável. Sem dado de saúde humana nem cartão armazenado (o gateway processa o pagamento)."
    ],
    [
      "Login e controle por perfil",
      "Login nos dois módulos; 4 perfis; filtro por clínica no servidor."
    ],
    [
      "Histórico e logs",
      "Não discutidos nas calls."
    ],
    [
      "Dados públicos",
      "Não há links sem login nem formulários públicos."
    ]
  ],
  "modulos_criticos": [
    {
      "nome": "Pagamento (Mercado Pago)",
      "detalhe": [
        "Cobrança no agendamento e confirmação de volta ao sistema."
      ],
      "mvp": "Cobrança e confirmação.",
      "futuro": "Nota fiscal e conciliação estão nas Exclusões."
    },
    {
      "nome": "Lembretes por push",
      "detalhe": [
        "Rotina agendada que envia push na data da próxima dose."
      ],
      "mvp": "Lembrete de vacina.",
      "futuro": ""
    }
  ],
  "roadmap": [
    [
      "MVP",
      "Autenticação, perfis e cadastro de clínicas",
      "Prioritário"
    ],
    [
      "MVP",
      "Agendamento e pagamento",
      "Prioritário"
    ],
    [
      "MVP",
      "Carteirinha de vacina e lembretes",
      "Prioritário"
    ],
    [
      "MVP",
      "Registro de atendimento",
      "Prioritário"
    ],
    [
      "MVP",
      "Gestão da agenda da clínica",
      "Prioritário"
    ],
    [
      "MVP",
      "Publicação nas lojas",
      "Prioritário"
    ],
    [
      "Futuro",
      "Prontuário completo",
      "Futuro"
    ],
    [
      "Futuro",
      "Migração do histórico das clínicas",
      "Futuro"
    ]
  ],
  "pontos_abertos": [
    "**1. Data de início:** para somar férias, provas e recesso (semanas off não somadas).",
    "**2. Contas de desenvolvedor Apple e Google:** o cliente precisa abrir na imersão; conta de empresa pode levar semanas."
  ],
  "stack": {
    "itens": [
      [
        "App mobile",
        "Expo (React Native), template CCE."
      ],
      [
        "Painel web e API",
        "Next.js, template CCE."
      ],
      [
        "Banco de dados",
        "MongoDB com Prisma."
      ],
      [
        "Autenticação",
        "Better Auth."
      ],
      [
        "Hospedagem",
        "Infra do CCE (ex.: Vercel)."
      ],
      [
        "Testes",
        "Vitest e Playwright."
      ]
    ],
    "nao_validado": [
      "Toda a stack é premissa a validar na Sprint de Refino e Prototipação (as calls não fixaram tecnologia)."
    ]
  },
  "cronograma": {
    "sprints": [
      [
        "Sprint 1",
        "Imersão, refino do escopo, validação do protótipo e setup. Pedir as contas Apple e Google.",
        "ponto 2",
        "imersao"
      ],
      [
        "Sprint 2",
        "Deploy inicial (1 semana) e início da autenticação.",
        "",
        "desenvolvimento"
      ],
      [
        "Sprint 3",
        "Autenticação, 4 perfis e separação por clínica.",
        "",
        "desenvolvimento"
      ],
      [
        "Sprint 4",
        "Cadastro de clínicas e agendamento no app.",
        "",
        "desenvolvimento"
      ],
      [
        "Sprint 5",
        "Gestão da agenda no painel e pagamento com Mercado Pago.",
        "",
        "desenvolvimento"
      ],
      [
        "Sprint 6",
        "Registro de atendimento e vacina, carteirinha de vacina.",
        "",
        "desenvolvimento"
      ],
      [
        "Sprint 7",
        "Rotina de lembretes por push e ajustes do app.",
        "",
        "desenvolvimento"
      ],
      [
        "Sprint 8",
        "Testes com o cliente, inclusive os testes de deploy.",
        "",
        "testes"
      ],
      [
        "Sprint 9",
        "Envio às lojas.",
        "ponto 2",
        "publicacao"
      ],
      [
        "Sprint 10",
        "Aprovação nas lojas e entrega.",
        "ponto 2",
        "publicacao"
      ]
    ],
    "duracao_obs": "mais as semanas off do calendário"
  },
  "prototipo": {
    "recebido": true,
    "tabela": [],
    "declaracao": "O protótipo segue integralmente as regras combinadas nas calls."
  },
  "dependencia_externa_sem_confirmacao": false,
  "dimensionamento": {
    "entrada": {
      "projeto": "PetAgenda, a partir do diagnóstico e da apresentação do protótipo (exemplo fictício)",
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
      "multitenancy": "separado",
      "fluxos_comuns": 3,
      "fluxos_simples": 0,
      "fluxos_rn_especifica": 1,
      "features_atipicas": 0,
      "formatos": [
        "app",
        "web"
      ],
      "fluxos_por_formato": {
        "app": {
          "comuns": 0,
          "simples": 0,
          "rn_especifica": 1,
          "atipicas": 0
        },
        "web": {
          "comuns": 2,
          "simples": 0,
          "rn_especifica": 0,
          "atipicas": 0
        },
        "compartilhado": {
          "comuns": 1,
          "simples": 0,
          "rn_especifica": 0,
          "atipicas": 0
        }
      },
      "integracoes": [
        "bi_doc",
        "uni_doc",
        "template"
      ],
      "dependencia_dados": false,
      "offline": "nao",
      "volume_alto": false,
      "rn_critica": false,
      "deploy_infra_cliente": false,
      "lojas": "normal"
    },
    "criterios": {
      "F1": "Base. As duas calls existem; referência citada no diagnóstico (não atípico).",
      "F2": "apresentação do protótipo: 4 perfis, Recepção e Veterinário com módulos próprios = grandes diferenças; dados separados por clínica.",
      "F3": "3 fluxos comuns (2.2, 2.4, 2.5) + 1 com RN específica (2.3, rotina agendada). Fator por fluxo: a rotina só no app (x1,2), dois fluxos só no painel (x1) e um nos dois códigos (x1,4). Mercado Pago bi_doc; push uni_doc.",
      "F4": "Base; cliente com validação semanal (transcrição · 12/03).",
      "F5": "Painel web + app.",
      "F6": "App comum nas lojas (apresentação do protótipo)."
    },
    "atencao": [
      "A regra \"rotina agendada vira RN específica\" ainda não foi calibrada; como fluxo comum, o provável cairia para 16,75 semanas (venda de 18)."
    ],
    "lacunas": [
      [
        "Data de início",
        "Data ou mês de início",
        "Qual é a data prevista de início?",
        "Semanas off não somadas"
      ]
    ],
    "precedente": "Projeto D (app nas lojas + painel web): 18 semanas vendidas. O PetAgenda tem pagamento, push e mais perfis.",
    "cortes": [
      [
        "Publicar como PWA em vez de app nas lojas",
        "−4 semanas na venda (20 → 16): F6 inteira (−2,5) + fator de formato"
      ],
      [
        "Juntar Recepção e Veterinário num perfil Clínica",
        "−2 semanas na venda (20 → 18): F2 −1 no central"
      ]
    ],
    "suposicoes": [
      "Mercado Pago e push classificados pela regra de peso fixo (serviços de mercado)."
    ],
    "fronteira": [],
    "imersao": [
      "Duração padrão de cada tipo de consulta.",
      "Campos da carteirinha.",
      "Texto dos lembretes."
    ]
  }
}
```
