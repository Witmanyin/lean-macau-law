# Lean Macau Law · Verificação bilingue da legislação de Macau

[English](README.md) · [繁體中文](README.zh-MO.md) · [Verificação contínua](https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml)

O projecto compara as remissões das versões chinesa e portuguesa da legislação de Macau. O Lean 4 verifica a estrutura extraída de cada versão. Em casos seleccionados, permite ainda verificar se duas leituras de uma disposição produzem resultados diferentes perante os mesmos factos. [Âmbito](CHARTER.md) · [Modelos, pressupostos e fontes](docs/LEGAL_MODELS.md)

## Cobertura

A amostra abrange **3 481 diplomas locais**. Em **2 653**, foi possível identificar pelo menos um número de artigo em cada língua. Nos restantes **828**, a base de dados contém números de artigos apenas em português. A cobertura inclui dois pares de excertos transcritos por OCR. Do Decreto-Lei n.º 6/87/M, o projecto recuperou apenas os números dos 42 artigos da publicação original em português. [Lista dos diplomas](data/census.tsv) · [Cobertura por língua](results/language-coverage.tsv) · [Fontes e resumos SHA-256](data/sources.tsv)

A amostra compreende 441 leis da Assembleia Legislativa da RAEM, 917 regulamentos administrativos da RAEM, 340 leis locais anteriores à transferência de administração e 1 783 decretos-leis. O projecto inclui ainda os 145 artigos do corpo da Lei Básica nas duas línguas e 16 códigos ou regimes publicados separadamente. [Estatísticas](results/counts.json)

## Resultados e interpretação

Em **210 pontos correspondentes de 152 diplomas**, os conjuntos de artigos referidos nas duas línguas diferem. A comparação reúne todas as remissões extraídas da mesma posição em cada versão. Dos 210 pontos, 192 pertencem aos diplomas da amostra local e 18 aos códigos ou regimes publicados separadamente. Cada ocorrência assinalada requer confronto com a publicação oficial para confirmar se as passagens correspondem e se a diferença tem consequências jurídicas. [Quadro das remissões](results/classified-bilingual-citation-sites.tsv) · [Classificação e resultados](docs/DEFECT_TAXONOMY.md) · [Verificação das designações dos diplomas](evidence/enactment-type-review.tsv)

O artigo 12.º do Regulamento Administrativo n.º 32/2018 ilustra o que se pode demonstrar em Lean. Para um apoio financeiro de exactamente **200 000 patacas**, a leitura literal da versão chinesa satisfaz tanto a condição de pagamento de uma só vez como a de pagamento em três prestações. Na versão portuguesa, só se verifica a segunda condição. O primeiro pagamento seria de 200 000 ou de 150 000 patacas, consoante a modalidade, uma diferença de **50 000 patacas**. [Modelo em Lean](MoLaw/Bilingual.lean) · [Boletim Oficial](https://bo.dsaj.gov.mo/bo/i/2018/47/regadm32.asp)

## Reprodução

Com Python 3.11 e Lean 4.12.0, execute os comandos abaixo na raiz do repositório. A compilação cobre os 76 módulos gerados. O verificador reconstrói os resultados a partir dos dados estruturais públicos e compara o conteúdo dos ficheiros. [Guia de reprodução](REPRODUCE.md)

```sh
python3 -m pip install -r requirements.txt
python3 -B -m unittest discover -s tests
bash tools/build-all.sh
```

Autor: Weiwen Yin, Universidade de Macau. [Citação](README.md#author-and-citation) · [Licença MIT](LICENSE)
