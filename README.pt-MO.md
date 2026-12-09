# Lean Macau Law · Verificação bilingue da legislação de Macau

[English](README.md) · [繁體中文](README.zh-MO.md) · [Verificação contínua](https://github.com/Witmanyin/lean-macau-law/actions/workflows/lean-verify.yml)

Este projecto usa Lean 4 para verificar a estrutura e as remissões das versões chinesa e portuguesa da legislação de Macau. Em casos seleccionados, formula duas leituras de uma disposição e verifica em que circunstâncias produzem resultados diferentes. O investigador pode consultar a edição e os pressupostos de cada modelo. [Âmbito](CHARTER.md) · [Modelos, pressupostos e fontes](docs/LEGAL_MODELS.md)

## Cobertura

O universo local compreende **3 481 diplomas**. Inclui 441 leis da Assembleia Legislativa da RAEM, 917 regulamentos administrativos da RAEM, 340 leis locais anteriores à transferência de administração e 1 783 decretos-leis. Cada diploma tem pelo menos um artigo identificado. **2 653 diplomas** têm artigos identificados nas duas línguas. Os restantes **828** estão representados apenas em português nesta edição. Dois pares bilingues provêm de excertos transcritos por OCR. Para o Decreto-Lei n.º 6/87/M recuperou-se apenas a numeração dos 42 artigos da publicação original em português. Existem traduções chinesas publicadas separadamente. [Lista dos diplomas](data/census.tsv) · [Cobertura por língua](results/language-coverage.tsv) · [Fontes e resumos SHA-256](data/sources.tsv)

O projecto inclui ainda os 145 artigos do corpo da Lei Básica nas duas línguas e 16 códigos ou regimes publicados separadamente. A contagem distingue as coordenadas de subdivisões e os endereços abreviados usados para localizar remissões. [Estatísticas](results/counts.json)

## Resultados e interpretação

A comparação das remissões conserva todos os destinos identificados na mesma coordenada de origem em cada língua. Os quadros usam unidades diferentes, como a ocorrência de uma remissão ou o diploma inteiro. A atribuição de um erro ao texto publicado exige confronto com a fonte. Das 23 ocorrências anteriormente classificadas como erros no tipo de diploma, duas têm confirmação na publicação chinesa. A remissão no artigo 302.º do Regime Jurídico da Propriedade Industrial foi corrigida com efeitos a partir de 7 de Janeiro de 2025. [Classificação e resultados](docs/DEFECT_TAXONOMY.md) · [Exame das 23 ocorrências](evidence/enactment-type-review.tsv)

O artigo 12.º do Regulamento Administrativo n.º 32/2018 fornece um exemplo. Para um apoio financeiro de exactamente 200 000 patacas, a leitura literal modelada da versão chinesa permite tanto o pagamento integral como o pagamento em prestações. Na versão portuguesa só se aplica o pagamento em prestações. O primeiro pagamento difere em 50 000 patacas entre as duas modalidades. A determinação do montante efectivamente pago exige a decisão administrativa do caso concreto. [Modelo em Lean](MoLaw/Bilingual.lean) · [Boletim Oficial](https://bo.dsaj.gov.mo/bo/i/2018/47/regadm32.asp)

## Reprodução

Com Python 3.11 e Lean 4.12.0, execute os comandos abaixo na raiz do repositório. A compilação cobre os 76 módulos gerados. O verificador reconstrói os resultados a partir dos dados estruturais públicos e compara o conteúdo dos ficheiros. [Guia de reprodução](REPRODUCE.md)

```sh
python3 -m pip install -r requirements.txt
python3 -B -m unittest discover -s tests
bash tools/build-all.sh
```

Autor: Weiwen Yin, Universidade de Macau. [Citação](README.md#author-and-citation) · [Licença MIT](LICENSE)
