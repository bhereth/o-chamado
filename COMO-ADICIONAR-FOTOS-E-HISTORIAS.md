# Como adicionar fotos e histórias ao site

Nada disso exige mexer em código. Depois de qualquer mudança, gere o site de novo com `quarto render` e publique.

## Fotos

1. Coloque o arquivo da foto na pasta **`fotos/`** (JPG ou PNG), direto nela ou numa subpasta por remetente, como `fotos/e-hereth-oct-1997/`. Fotos de até ~2.000 px de largura e ~500 KB deixam o site leve. (A pasta `images/` guarda só as imagens do próprio site, como mapas e o quadro do presidente.)
2. Abra **`data/fotos.csv`** (no Excel ou num editor de texto) e acrescente **uma linha** para a foto. As colunas, na ordem da planilha:

| coluna | o que pôr | exemplo |
|---|---|---|
| `arquivo` | nome do arquivo, a partir de `fotos/` | `canoas-1998.jpg` ou `e-hereth-oct-1997/canoas-1998.jpg` |
| `mes` | opcional: mês da foto (`AAAA-MM`) | `1999-08` |
| `tags` | opcional: onde a foto aparece além da seção Fotos (veja abaixo), separadas por `;` | `area:gramado;zone:caxias do sul` |
| `cortesia` | quem tirou ou mandou a foto | `Élder Hereth` |
| `link` | opcional: link da fonte, se a foto veio de um site | |
| `licenca` | opcional: licença, para fotos do Wikimedia Commons etc. | `CC BY-SA 4.0` |
| `editar` | opcional: anotação de trabalho (o que falta preencher); não aparece no site | `PREENCHER: legenda` |
| `legenda_pt` | legenda em português | `Batismo em Canoas.` |
| `legenda_en` | legenda em inglês | `A baptism in Canoas.` |

O programa lê as colunas pelo nome do cabeçalho, então a ordem não importa para o site. Ela existe só para facilitar o preenchimento: dados principais primeiro, legendas por último.

**Onde a foto aparece:** toda foto da planilha aparece na seção **Fotos**, que mostra todas em ordem aleatória. Os outros lugares vêm só das `tags`. Não há mais galerias no fim das seções. As fotos do carrossel do topo, do Templo, dos Woodward e de Contato estão colocadas à mão no site; a linha delas na planilha serve para a seção Fotos e para o crédito.

### Tags: fotos nos quadros e nos detalhes dos missionários

Copie os identificadores de **`data/photo-tag-reference.csv`**, gerado automaticamente a cada renderização. Ele lista a tag, o nome e o contexto (zonas de uma área ou datas de um missionário). Não edite esse arquivo: edite a coluna `tags` de `fotos.csv`.

- `area:marau`: câmera ao lado da área no quadro e botão no histórico da área.
- `zone:caxias do sul`: câmera ao lado do nome da zona, inclusive nos cartões fechados do celular.
- `missionary:e-hereth-1997-10`: botão Fotos nos detalhes desse missionário; nenhum ícone junto ao nome dele no quadro.
- Combine tags com ponto e vírgula: `area:gramado;zone:caxias do sul`. A mesma foto pode estar em várias galerias sem duplicação.
- `arrival:1997-10` ou `departure:1999-08`: foto de chegada ou despedida. Ela aparece no painel **Chegadas e saídas** daquele mês (o mês ganha um ícone de câmera) e na jornada, no escritório, quando a jornada chega à etapa correspondente. Preencha também `mes` com o mesmo mês. Só `mes`, sem essa tag, não coloca a foto no painel.
- Uma foto pode ter várias tags do mesmo tipo, por exemplo duas zonas numa reunião conjunta: `zone:santo angelo;zone:ijui`.

As tags são independentes: uma tag de área não marca automaticamente todas as zonas onde ela esteve. No quadro de transferências, as câmeras mostram fotos sem data e fotos do mês selecionado. As galerias abertas na jornada ou nos detalhes mostram todas as fotos vinculadas.

Use a identidade exata para missionários com o mesmo nome e para áreas ambíguas. Por exemplo, `area:rio branco|poa` e `area:rio branco|serra` são áreas diferentes. Tags conhecidas inválidas ou ambíguas interrompem a geração com uma mensagem e sugestões, em vez de ligar a foto ao lugar errado. Iniciais, autoria e cortesia nunca são usadas para deduzir quem aparece numa foto.

Outros tipos, como `event:natal-1997`, são aceitos e indexados, mas só passam a aparecer em um novo local quando esse tipo ganha uma regra de exibição. Os tipos internos são `area`, `zone`, `missionary`, `arrival` e `departure`. O programa também aceita `zona` e `missionario`, mas use os nomes em inglês para a planilha ficar uniforme. Se seu CSV usa `;` como separador de colunas, coloque entre aspas o campo que contém várias tags.

Para verificar a lógica: `node --test scripts/photo-tags.test.mjs`. Para atualizar a referência sem renderizar: `node scripts/build-conteudo.mjs` (depois de atualizar `quadro.json` com `node scripts/build-data.mjs`, se os registros mudaram).

O crédito é montado sozinho:
- sem licença nem link → "Foto: cortesia do Élder Hereth" / "Photo courtesy of Elder Hereth";
- com link e sem licença → "Foto: Church News, 2007";
- com licença → "Foto: Ricardo630, Wikimedia Commons, CC BY 3.0".

Ao gerar o site, o terminal mostra `[build-conteudo] N fotos, N histórias` e avisa (⚠) se algum arquivo não existe ou se o mês não foi reconhecido. Uma tag errada ou ambígua interrompe a geração com a lista do que corrigir.

Antes de publicar uma foto com pessoas, confirme que quem mandou concorda com a publicação. Só cite nomes na legenda com a permissão da pessoa. Se alguém pedir para tirar uma foto ou o nome, apague a linha da planilha (ou o nome da legenda) e gere o site de novo. A seção Fotos avisa isso aos visitantes.

## Nomes e títulos (legendas e histórias)

**Élder** e **Síster** seguidos de um nome são títulos e sempre vão com letra maiúscula, nos dois idiomas: "o Élder Hastings", "a Síster Woodward"; "Elder Hastings", "Sister Woodward". O mesmo vale para **Presidente** e **Irmã/Irmão** antes de um nome ("o Presidente Volmir", "a Irmã Vera"). Sem nome, são palavras comuns: "os élderes", "as síster", "as missionárias", "o presidente do ramo".

Para a esposa do presidente da missão e para as missionárias, o site usa **Síster** em português (não "irmã"), como em "o Presidente e a Síster Woodward".

## Histórias

Há dois formatos, ambos na pasta **`historias/`**. Arquivos que começam com `_` são ignorados.

**Bilíngue (`.json`)**, o formato das histórias já publicadas. Uma história por arquivo, com o mesmo texto em português e inglês:

```json
{
  "id": "silent-night-in-two-languages",
  "author": "Élder Hereth",
  "area": "Santa Rosa",
  "approximateMonth": "1997-12",
  "tags": "area:cruzeiro;area:santa rosa;missionary:e-hereth-1997-10",
  "languages": {
    "en": { "title": "Silent Night in Two Languages", "paragraphs": ["…", "…"] },
    "pt-BR": { "title": "Noite Feliz em dois idiomas", "area": "Santa Rosa", "paragraphs": ["…", "…"] }
  },
  "source": { "document": "…", "adaptationNote": "…" }
}
```

- `id`: igual ao nome do arquivo, sem `.json`. É ele que as fotos usam para se ligar à história.
- `author`: o nome usado na missão (`Élder Hereth`, não o nome completo).
- `area`: como aparece no cartão. Se o nome muda de um idioma para outro, ponha a versão em português em `languages.pt-BR.area` (por exemplo `MTC` → `CTM`).
- `approximateMonth`: mês da história (`AAAA-MM`). Ordena a lista e aparece no cartão.
- `tags`: as mesmas tags das fotos (veja acima e `data/photo-tag-reference.csv`). Use a área do quadro, que pode não ser o nome da cidade. Em dezembro de 1997, por exemplo, o Élder Hereth estava na área **Cruzeiro**, em Santa Rosa. Com `area:` a história ganha um botão **Histórias** na janela da área no quadro; com `missionary:`, nos detalhes do missionário.
- `source`: opcional. Quando existe, o cartão mostra "Adaptado do diário de missão do autor".

**Um idioma (`.md`)**, mais simples, para histórias que chegam por e-mail:

1. Copie **`historias/_modelo.md`** com um nome novo, por exemplo `historias/1998-chuva-em-canoas.md`.
2. Troque os campos do topo (`titulo`, `autor`, `ano`, `area`, `idioma`) e escreva a história embaixo, com uma linha em branco entre os parágrafos. Também são aceitos `mes` (`AAAA-MM`) e `tags`.
3. Gere o site de novo.

**Fotos de uma história:** em `data/fotos.csv`, acrescente `story:<id>` às `tags` da foto, por exemplo `story:silent-night-in-two-languages`. A foto aparece dentro da história, e o visualizador de fotos ganha um link "Ler a história". Uma foto pode estar em mais de uma história. Um `story:` com um id que não existe interrompe a geração.

As histórias aparecem na seção **Histórias**, da mais antiga para a mais recente, no idioma de quem lê (ou no outro, se só houver um).

O botão "Mandar uma história" abre um e-mail para info@ochamado.org com um modelo: título, nome na missão, ano, área, a história e a autorização para publicar. Quando chegar uma, é só passá-la para um arquivo como acima.
