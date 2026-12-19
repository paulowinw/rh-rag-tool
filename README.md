# Template de Workspace de Carreira, Currículos e Busca de Vagas com IA

Um workspace pronto para uso que combina **agentes de carreira com IA**, **skills reutilizáveis de busca de vagas**, uma **estrutura de pastas organizada** e um **template de CV Master `.docx` no padrão brasileiro e amigável para ATS** (preenchido com dados fictícios de exemplo).

## Estrutura de Pastas

```text
.
├── AGENTS.md                 # Regras do workspace e perfil do candidato (edite primeiro!)
├── README.md                 # Este guia rápido (PT-BR)
├── 1- CVs/
│   └── CV/
│       └── CVMasterV1.docx   # Template de CV Master brasileiro (dados fictícios)
├── 2- Opportunities/
│   └── README.md             # Esquema do CSV rastreador de vagas e guia de pastas por empresa
├── My STAR cases/
│   └── STAR_Template.md      # Template de casos STAR comportamentais / arquiteturais
└── .agents/
    ├── agents/
    │   ├── hr-consultant.md  # Estrategista tático por vaga
    │   └── hr-manager.md     # Avaliador rigoroso de ATS e coach de carreira
    └── skills/
        ├── application-kit-builder/
        ├── cv-ats-auditor/
        ├── cv-builder/
        ├── interview-prep-and-mock/
        ├── job-opportunity-matcher/
        ├── master-cv-builder/
        ├── offer-compensation-comparator/
        └── open-job-pos-link-on-chrome/
```

## Início Rápido (5 Passos)

1. **Personalize o `AGENTS.md`:** Substitua todos os campos `<PLACEHOLDER>` pelo seu nome, links, stack, cargos-alvo, localidades e objetivos.
2. **Crie seu CV Master real:** Abra `1- CVs/CV/CVMasterV1.docx` para inspecionar o layout do template brasileiro (`A4`, corpo `Montserrat 11pt`, títulos `Arial 18pt`, separadores horizontais `#A0A0A0`, hyperlinks clicáveis e zero tabelas). Substitua os dados de exemplo (**Lucas Ferreira Mendes**) pelo seu histórico profissional real e salve como uma nova versão (ex.: `CVMasterV2.docx` ou `CV<SeuNome>V1.docx`).
3. **Adicione seus Casos STAR:** Crie arquivos `.md` ou `.docx` dentro de `My STAR cases/` usando `STAR_Template.md` para que os agentes possam citar métricas reais verificadas ao adaptar currículos, cartas de apresentação e simulações de entrevista.
4. **Busque e Acompanhe Vagas:** Peça ao agente (ou ao `hr-consultant`) para buscar e pontuar vagas em arquivos CSV dentro de `2- Opportunities/` com IDs hexadecimais únicos de 6 caracteres.
5. **Adapte e Audite Candidaturas:** Referencie qualquer vaga pelo ID hexadecimal, nome da empresa ou descrição da vaga (JD) colada para gerar:
   - `Keywords.md`, `Introduction.md`, `CoverLetter.md` (`application-kit-builder`)
   - Um CV `.docx` adaptado de 2 a 3 páginas (`cv-builder`)
   - Uma auditoria ATS direta de 100 pontos (`cv-ats-auditor` / `hr-manager`)
   - `InterviewPrep.md` específico para a empresa ou entrevistas simuladas ao vivo (`interview-prep-and-mock`)
   - Comparações de propostas CLT vs. PJ vs. USD/EUR (`offer-compensation-comparator`)

## Requisitos de Python

Os scripts auxiliares em `.agents/skills/*/scripts/` exigem Python 3.9+ e `python-docx`:

```bash
pip install python-docx
```

Para validação automática da contagem de páginas em PDF no `cv_builder.py` e no `docx_helper.py`, instale opcionalmente **LibreOffice** (`soffice`) e **Poppler** (`pdfinfo`).
