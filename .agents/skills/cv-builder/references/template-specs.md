# CV Builder Template Specifications

## 1. Brazil Standard Template (`MasterPHPTechLead` Style)

- **Canonical Template Source:** `1- CVs/CV/CVMasterV1.docx`
- **Applies To:** All CVs created inside `1- CVs/2- Brasil/` and Brazil-targeted opportunities in `2- Opportunities/2- Brasil/`.
- **Language:** PT-BR (unless the target job posting is explicitly in English).

### Exact Page & Margin Geometry
- **Paper Size:** A4 (`8.27"` × `11.69"`)
- **Margins:** Top `0.30"`, Bottom `0.30"`, Left `0.20"`, Right `0.20"`

### Exact Typography & Paragraph Spacing (DO NOT SHRINK)
| Element | Font Family | Size | Weight / Color | Paragraph Spacing & Alignment |
| :--- | :--- | :---: | :--- | :--- |
| Candidate Name | `Montserrat` | `18pt` (`sz=36`) | Bold, Black | `before=0, after=20, line=240`, Left |
| Contact Info Lines | `Montserrat` | `11pt` (`sz=22`) | Labels Bold, Values Regular | `before=0, after=20` (after=40 on links line), Left |
| Hyperlinks (Email, LinkedIn, Website, GitHub) | `Montserrat` | `11pt` (`sz=22`) | `#1155cc`, Single Underline | Real OOXML `<w:hyperlink>` in document body |
| Horizontal Section Separator | VML `<v:rect o:hr="t">` | `1.5pt` height | Fill `#A0A0A0`, `stroked="f"` | `before=80, after=40, line=240`, Center |
| Section Headings (`RESUMO PROFISSIONAL`, `FORMAÇÃO ACADÊMICA`, `EXPERIÊNCIA PROFISSIONAL`, `DESTAQUES`, `COMPETÊNCIAS TÉCNICAS E DE LIDERANÇA`, `CURSOS E CERTIFICAÇÕES`) | `Arial` | `18pt` (`sz=36`) | Bold, `#000000` | `before=80, after=60, line=240`, Left |
| Body Paragraphs (Summary, Education) | `Montserrat` | `11pt` (`sz=22`) | Regular | Summary: `before=0, after=40`; Education: `before=0, after=20` |
| Company Header (`Company \| Domain \| Location`) | `Montserrat` | `11pt` (`sz=22`) | Bold | `before=40, after=10, line=240`, Justified (`both`) |
| Role Line (`Cargo: <Title>`) | `Montserrat` | `11pt` (`sz=22`) | `Cargo:` Bold, Title Regular | `before=0, after=10, line=240`, Justified (`both`) |
| Period Line (`Período: <MM/YYYY - MM/YYYY>`) | `Montserrat` | `11pt` (`sz=22`) | `Período:` Bold, Dates Regular | `before=0, after=10, line=240`, Justified (`both`) |
| Activities Label (`Atividades:`) | `Montserrat` | `11pt` (`sz=22`) | Bold | `before=0, after=20, line=240`, Justified (`both`) |
| Experience Bullets (3–4 per role) | `Montserrat` | `11pt` (`sz=22`) | `Lead-in: ` Bold + Body Regular | `numId=1, ilvl=0` (`●`), `before=0, after=30, line=240`, Justified (`both`) |

---

## 2. JSON Spec Schema for `cv_builder.py build`

Use this JSON structure when generating a Brazil CV with `cv_builder.py build`:

```json
{
  "template": "1- CVs/CV/CVMasterV1.docx",
  "language": "pt-BR",
  "header": {
    "name": "<YOUR_FULL_NAME>",
    "location_line": "Your Neighborhood - City – State",
    "phone": "+55 11 90000-0000",
    "cnh": "A/B",
    "email": "<YOUR_EMAIL>",
    "linkedin": "https://www.linkedin.com/in/<your-profile>/",
    "website": "https://your-website.example.com",
    "github": "https://github.com/<your-username>"
  },
  "sections": {
    "summary_title": "RESUMO PROFISSIONAL",
    "summary_paragraphs": [
      "Paragraph 1...",
      "Paragraph 2..."
    ],
    "education_title": "FORMAÇÃO ACADÊMICA",
    "education_items": [
      "Ensino Superior (Tecnologia em Gestão da Tecnologia da Informação) | Example University | Concluído em: 2013",
      "Ensino Superior (Tecnologia da Informação) | Example University | Concluído em: 2009",
      "Inglês | Fluência Profissional Completa (Imersão Avançada na International experience / certification)",
      "Espanhol | Fluência / Nível Avançado (Comunicação profissional e vivência multicultural)"
    ],
    "experience_title": "EXPERIÊNCIA PROFISSIONAL",
    "experiences": [
      {
        "company_line": "Example Company | SaaS & Cloud | São the candidate",
        "role": "Tech Lead & Arquiteto de Software",
        "period": "03/2025 - 06/2026",
        "bullets": [
          {"lead": "Liderança Técnica, Squads & Governança de Engenharia:", "text": "..."},
          {"lead": "PHP 8.x Moderno, Qualidade & Testes Automatizados:", "text": "..."},
          {"lead": "Arquitetura Serverless AWS, CI/CD & IaC:", "text": "..."},
          {"lead": "Modernização de Pipelines de Dados (>100GB) & SageMaker:", "text": "..."}
        ]
      }
    ],
    "highlights_title": "DESTAQUES",
    "highlights": [
      {"lead": "EXAMPLE PROJECT (OBSERVABILITY & RELIABILITY):", "text": "..."}
    ],
    "skills_title": "COMPETÊNCIAS TÉCNICAS E DE LIDERANÇA",
    "skills": [
      {"lead": "Ecossistema PHP & Arquitetura:", "text": "..."}
    ],
    "courses_title": "CURSOS E CERTIFICAÇÕES",
    "courses": [
      "Learn Laravel The Right Way – Program With Gio, 2026"
    ]
  }
}
```

> [!NOTE]
> `highlights`, `skills`, and `courses` are optional or selectable subsets—include only what fits cleanly within the **2–3 page** target without shrinking fonts or reducing any included job experience below **3–4 bullets**.

---

## 3. The US Standard Template (`MultiLang/CVTemplateV2.docx` — Max 2 Pages)

- **Canonical Template Source (EXCLUSIVE):** `1- CVs/3- The US/MultiLang/CVTemplateV2.docx` (never substitute another `.docx` as the US layout template; `1- CVs/CV/CVMasterV1.docx` is used only as a verified career-fact dictionary).
- **Applies To:** All CVs created inside `1- CVs/3- The US/` and US / Canada / Australia / Remote USD opportunities in `2- Opportunities/3- The US/`.
- **Language:** English.
- **Page Limit:** **Maximum of 2 pages** (`<= 2` pages).

### Exact Page & Border Geometry (DO NOT ALTER)
- **Paper Size:** US Letter (`8.50"` × `11.00"`, `w=12240, h=15840` twips)
- **Section Margins (`w:pgMar`):** Top `0.20"` (`288`), Bottom `0.20"` (`288`), Left `1.00"` (`1440`), Right `1.00"` (`1440`), Header `0.50"` (`720`), Footer `0.50"` (`720`)
- **Effective Page Borders via Paragraph Indents (`w:ind`):**
  - Regular paragraphs, header, section headings, and horizontal separators: `left="-1260", right="-1260", firstLine="0"` (giving `0.125"` effective left/right page borders and `8.25"` usable line width)
  - Bulleted paragraphs: `left="-900", right="-1260", hanging="360"` (`numId=2` in Experience, `numId=1` in Projects)

### Exact Typography, Spacing & Sections (DO NOT SHRINK)
- **Font Family:** `Arial` throughout (`docDefaults` + runs)
- **Default Line Spacing:** `1.15` (`w:line="276" w:lineRule="auto"`), character spacing `0`
- **Candidate Name:** `Arial 17pt` (`sz=34`), Bold
- **Contact Hyperlinks (`Email`, `Website`, `LinkedIn`, `GitHub`):** `Arial 10pt` (`sz=20`), `#1155cc`, Single Underline, real OOXML `<w:hyperlink>` in document body
- **Horizontal Section Separator:** VML `<v:rect o:hr="t" o:hrstd="t" o:hralign="center" style="width:0.0pt;height:1.5pt" fillcolor="#A0A0A0" stroked="f"/>` in its own paragraph
- **Section Headings (EXACT SECTIONS ONLY):** `Arial 15pt` (`sz=30`), Bold:
  1. `Education`
  2. `Experience`
  3. `Projects` *(may be renamed to `Projects and Highlights`)*
  4. `Skills`
  *(Do NOT add a Summary or Courses section.)*
- **Role / Company / Period Line:** `Arial 10pt` (`sz=20`), Bold, single line `<Role Title>\t<Company>\t<Month YYYY - Month YYYY>`
- **Experience Bullets & `Leveraged knowledge`:** `Arial 10pt` (`sz=20`), `numId=2`, 2–4 concise impact bullets + final bullet starting with underlined `Leveraged knowledge` (`u="single"`) followed by ` in <Tech Stack>`.
- **Projects / Projects and Highlights Items:** Bold `Arial 10pt` title (with optional clickable hyperlink) + `Arial 10pt` bullets (`numId=1`).
- **Skills:** `Arial 10pt` with Bold category labels (e.g., `Proficient:`, `Frameworks & Cloud:`, `Prior Experience:`).

---

## 4. Other Non-Brazil Regional Templates (`AGENTS.md`)

- **Irlanda / Europe (`1- CVs/1- Irlanda/`):** Language **English**. Inspect and clone a populated template from the matching `1- CVs/1- Irlanda/` folder.
- **Portugal (`1- CVs/Portugal/`):** Language **PT** (`Português/`) or **EN** (`Inglês/`). Inspect and clone a populated template from the matching subfolder.

In all regions, preserve the template's native font sizes and page borders, keep rich bullets per selected job experience, include **section separators** and **clickable hyperlinks** (LinkedIn, `your-website.example.com`, GitHub), and respect the regional page limit (`2–3 pages` for Brazil/non-US; `<= 2 pages` for The US).
