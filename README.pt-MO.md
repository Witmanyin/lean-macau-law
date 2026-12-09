<p align="center">
  <img src="assets/banner.svg" alt="Lean Macau Law · O Direito de Macau em Lean 4" width="900">
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-MO.md">繁體中文（澳門）</a> · <strong>Português (Macau)</strong> · <a href="docs/DEFECT_TAXONOMY.md">Taxonomia de Anomalias</a> · <a href="REPRODUCE.md">Reprodução</a> · <a href="CHARTER.md">Carta do Projecto</a>
</p>

<p align="center">
  <a href="https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml"><img src="https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml/badge.svg" alt="Lean 4 Kernel Verification"></a>
  <img src="https://img.shields.io/badge/Lean_4-v4.12.0-0B3D36" alt="Lean 4 v4.12.0">
  <img src="https://img.shields.io/badge/Theorems-30%2C043_(0_sorry)-C59B27" alt="30,043 Theorems">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License"></a>
</p>

# Lean Macau Law · O Direito da RAEM em Lean 4

Legislação da Região Administrativa Especial de Macau (RAEM), formalizada no assistente de provas **Lean 4** nas duas línguas oficiais (**chinês** e **português**), permitindo ao núcleo (*kernel*) do Lean verificar a estrutura normativa, as remissões internas e externas, a vigência temporal (`Status`) e a equivalência normativa bilingue (`Eq`).

Inspirado em [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law) e [`richardsondx/lean-canadian-law`](https://github.com/richardsondx/lean-canadian-law), adaptado à tradição romano-germânica, ao bilinguismo oficial (Decreto-Lei n.º 101/99/M e artigo 9.º da Lei Básica) e à evolução multi-temporal do ordenamento jurídico de Macau.

> **Nota sobre Direitos de Autor e Alcance Jurídico**: Este repositório não redistribui o texto integral das compilações do *Boletim Oficial da RAEM* nem do portal *LegisMac*, publicando apenas coordenadas estruturais bijetivas (`ns × art × suf × par × item`), grafos de remissões e teoremas verificados em Lean 4. A verificação formal identifica anomalias estruturais, remissões pendentes e divergências sob modelos explícitos de leitura, não substituindo a interpretação jurídica nem a consulta das fontes oficiais ([bo.dsaj.gov.mo](https://www.bo.dsaj.gov.mo)).

---

## Âmbito e Contagens Verificadas pelo Kernel

Todas as contagens constam de [`results/counts.json`](results/counts.json) e são auditadas por [`tools/verify_repo.py`](tools/verify_repo.py):

- **Cobertura do Recenseamento Legislativo Local**: **`3.481 / 3.481` (`100,00%`)** dos diplomas locais pós-1976 (Leis da Assembleia Legislativa, Decretos-Leis e Regulamentos Administrativos da RAEM)
- **Lei Básica e Grandes Códigos**:
  - **Lei Básica da RAEM**: `145` artigos em português e `145` em chinês ([`MoLaw/BasicLaw.lean`](MoLaw/BasicLaw.lean))
  - **16 Códigos e Regimes Publicados em Separado (`16 / 16`)**: *Código Civil*, *Código de Processo Civil*, *Código Comercial*, *Código de Processo Penal*, *Código Penal*, *RJPI*, *Código do Registo Civil*, *Código do Notariado*, *CPAC*, *CPA*, *Código do Registo Predial*, *Regime das Custas*, *Código do Registo Comercial*, *Regulamento do Código da Estrada*, *Código de Processo do Trabalho* e *Código da Estrada*
- **Diplomas Jurídicos Distintos Formalizados**: **`3.498`** (**`6.168` textos oficiais**: `2.670` pares bilingues chinês-português + `828` diplomas históricos pré-1999 apenas com texto electrónico em português)
- **Artigos Codificados**: **`129.913`**
- **Subdivisões Codificadas**: **`504.777`** (números e alíneas — **`634.690`** nós normativos endereçáveis)
- **Remissões Verificadas pelo Kernel do Lean 4**: **`73.490`** (`25.232` internas, `20.899` externas, `27.359` relativas a *número anterior / números anteriores*)
- **Teoremas Verificados em Lean 4**: **`30.043`** em `83` ficheiros `.lean` (**`0 sorry` · `0 admit` · `0 axiom`**).

---

## Principais Descobertas Verificadas

Consulte a classificação completa em [`docs/DEFECT_TAXONOMY.md`](docs/DEFECT_TAXONOMY.md):

1. **Erros de Designação Hierárquica (*número anterior* vs. *artigo anterior* / *alínea anterior*)**:
   - **Código Comercial, art. 811.º, n.º 1**: O texto chinês remete para o «número anterior» (`上款`) logo no n.º 1, enquanto o texto português remete correctamente para *«o artigo anterior»* (art. 810.º).
   - **Lei n.º 27/2024 (`ns10`), art. 54.º, n.º 1**: Ambos os textos (chinês e português) remetem para *«no número anterior»* no próprio n.º 1 (visando o art. 53.º).
   - **Lei n.º 26/2024 (`ns4`), art. 2.º**: Artigo de parágrafo único onde o texto português refere *«no número anterior»*, enquanto o texto chinês refere correctamente «artigo anterior» (`上條`).
   - **Lei n.º 26/2024 (`ns2`, Incentivos Fiscais à Indústria), art. 4.º, n.º 1, al. e)**: O texto chinês remete para «imóveis referidos no número anterior» (visando a alínea d), imóveis industriais), ao passo que o texto português omite a restrição no n.º 1, al. e) — divergência formalizada em três níveis em [`MoLaw/Bilingual.lean`](MoLaw/Bilingual.lean), incluindo a convergência sistemática por força do n.º 4 do mesmo artigo.
2. **Remissões Pendentes em Normas Sancionatórias e Rotura Pós-Revogação**:
   - **RJPI (`CODE:97/99/M`), art. 302.º** (multa até MOP 500.000): Remete, em ambas as línguas, para a *alínea b) do n.º 1 do artigo 236.º*, mas o art. 236.º não possui números.
   - **Lei n.º 9/2018 (IAM), art. 30.º, n.º 2**: Mantém remissão para o n.º 2 do art. 20.º já revogado (`2**`).
3. **Troca de Tipo de Diploma (`Lei` vs. `Decreto-Lei`, `23` casos em [`classified-external-miscitations.tsv`](results/classified-external-miscitations.tsv))**:
   - **Regulamento Administrativo n.º 46/2021** (texto português): Quatro artigos citam *`Lei n.º 58/90/M`* quando o diploma real é o *`Decreto-Lei n.º 58/90/M`*.
4. **Anomalias de Compilação HTML Oficial**:
   - **Código Civil (`CODE:39/99/M`)**: A versão HTML chinesa omite os cabeçalhos dos artigos `851.º` e `1399.º`, fundindo o respectivo conteúdo nos artigos `850.º` e `1398.º`.

---

## Verificação Local

```bash
git clone https://github.com/Witmanyin/lean-macau-law.git
cd lean-macau-law
bash tools/build-all.sh
```

## Autor e Licença

- **Autor**: Weiwen Yin (Departamento de Governo e Administração Pública, Universidade de Macau / *Department of Government and Public Administration, University of Macau*, `wwyin@um.edu.mo`)
- **Licença**: MIT License ([`LICENSE`](LICENSE))
