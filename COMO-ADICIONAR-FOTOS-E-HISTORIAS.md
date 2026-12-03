# Como adicionar fotos e histórias ao site

Nada disso exige mexer em código. Depois de qualquer mudança, gere o site de novo com `quarto render` e publique (veja **Publicar**, no fim).

## Fotos

1. Coloque o arquivo da foto na pasta **`fotos/`** (JPG ou PNG), direto nela ou numa subpasta por remetente, como `fotos/e-hereth-oct-1997/`. Fotos de até ~2.000 px de largura e ~500 KB deixam o site leve. (A pasta `images/` guarda só as imagens do próprio site, como mapas e o quadro do presidente.)
2. Abra **`data/fotos.csv`** (no Excel ou num editor de texto) e acrescente **uma linha** para a foto. As colunas, na ordem da planilha:

| coluna | o que pôr | exemplo |
|---|---|---|
| `arquivo` | nome do arquivo, a partir de `fotos/` | `canoas-1998.jpg` ou `e-hereth-oct-1997/canoas-1998.jpg` |
| `mes` | opcional: mês da foto (`AAAA-MM`) | `1999-08` |
| `tags` | opcional: onde a foto aparece além da seção Fotos (veja abaixo), separadas por `;` | `area:gramado;zone:caxias do sul` |
| `cortesia` | quem tirou ou mandou a foto | `Élder Hereth` |
| `legenda_pt` | legenda em português | `Batismo em Canoas` |
| `legenda_en` | legenda em inglês | `A baptism in Canoas` |

O programa lê as colunas pelo nome do cabeçalho, então a ordem não importa para o site. Ela existe só para facilitar o preenchimento: dados principais primeiro, legendas por último.

**Legendas:** sem ponto final, a não ser que a legenda seja uma frase completa ("Batismo em Canoas", não "Batismo em Canoas."). Para os títulos antes de nomes, veja **Nomes e títulos**, abaixo.

**Onde a foto aparece:** toda foto da planilha aparece na seção **Fotos**, em ordem aleatória. Cada página tem até duas fotos de quem mandou menos, para que não se percam entre as de quem mandou mais. Os outros lugares vêm só das `tags`.

**A planilha é só para fotos dos missionários.** As fotos do carrossel do topo (do Élder George) estão colocadas à mão no site e não estão na planilha, então não aparecem na seção Fotos. Imagens de outras fontes (o Templo, o retrato dos Woodward, a Serra Gaúcha em Sobre) ficam em `images/`, fora da planilha: estão colocadas à mão na página, com o crédito e a licença escritos junto delas.

### Tags: fotos nos quadros, nos detalhes dos missionários e nas histórias

Copie os identificadores de **`data/photo-tag-reference.csv`**, gerado automaticamente a cada renderização. Ele lista a tag, o nome e o contexto (zonas de uma área ou datas de um missionário). Não edite esse arquivo: edite a coluna `tags` de `fotos.csv`.

- `area:marau`: câmera ao lado da área no quadro e botão no histórico da área.
- `zone:caxias do sul`: câmera ao lado do nome da zona, inclusive nos cartões fechados do celular.
- `missionary:e-hereth-1997-10`: botão Fotos nos detalhes desse missionário; nenhum ícone junto ao nome dele no quadro. O nome também aparece embaixo da foto ampliada, em **Nesta foto**, na ordem das tags (por exemplo, da esquerda para a direita).
- `sender:e-silva-1999-02`: quem mandou a foto, só quando a `cortesia` não basta (veja **Fotos enviadas**, abaixo).
- `arrival:1997-10` ou `departure:1999-08`: foto de chegada ou despedida. No mês correspondente da seção Missionários, ela aparece acima da lista de nomes: a de chegada no painel **Chegadas**, a de despedida no painel **Saídas** (e o mês ganha um ícone de câmera). Também aparece na jornada, no escritório, quando a jornada chega à etapa correspondente. Preencha também `mes` com o mesmo mês. Só `mes`, sem essa tag, não coloca a foto no painel.
- `story:silent-night-in-two-languages`: a foto aparece no topo dessa história (veja **Histórias**, abaixo).
- Combine tags com ponto e vírgula: `area:gramado;zone:caxias do sul`. A mesma foto pode estar em várias galerias sem duplicação. Uma foto pode ter várias tags do mesmo tipo, por exemplo duas zonas numa reunião conjunta: `zone:santo angelo;zone:ijui`.

As tags são independentes: uma tag de área não marca automaticamente todas as zonas onde ela esteve. No Quadro do Presidente, as câmeras mostram só as fotos com `mes` igual ao mês selecionado; fotos sem `mes` não aparecem ali. As galerias abertas na jornada ou nos detalhes mostram todas as fotos vinculadas, com ou sem data.

Use a identidade exata para missionários com o mesmo nome e para áreas ambíguas. Por exemplo, `area:rio branco|poa` e `area:rio branco|serra` são áreas diferentes. Tags conhecidas inválidas ou ambíguas interrompem a geração com uma mensagem e sugestões, em vez de ligar a foto ao lugar errado. Iniciais, autoria e cortesia nunca são usadas para deduzir quem aparece numa foto. Só marque com `missionary:` quem aparece na foto.

Os tipos com lugar no site são `area`, `zone`, `missionary`, `sender`, `arrival`, `departure` e `story`. Outros tipos, como `event:natal-1997`, são aceitos e guardados, mas só passam a aparecer em algum lugar quando ganham uma regra de exibição. O programa também aceita `zona` e `missionario`, mas use os nomes em inglês para a planilha ficar uniforme. Se seu CSV usa `;` como separador de colunas, coloque entre aspas o campo que contém várias tags.

O crédito é montado sozinho a partir de `cortesia`: "Foto: cortesia do Élder Hereth" / "Photo courtesy of Elder Hereth".

### Fotos enviadas: de quem é a foto

O botão **Fotos enviadas**, nos detalhes do missionário, reúne as fotos que ele mandou ou compartilhou. Isso não diz que ele aparece na foto: para isso existe a tag `missionary:`, que alimenta o botão **Fotos**.

- **Normalmente basta a `cortesia`.** Na geração, o programa procura na lista de missionários o nome que está em `cortesia`. Se só um missionário tem esse nome, a foto é ligada a ele, sem nenhuma tag. Por exemplo, as fotos com `Élder Barcellos` em `cortesia` vão para o único Élder Barcellos da lista.
- **Escreva o nome como na coluna `label`** de `data/photo-tag-reference.csv`, com título e acentos: `Síster Corrêa` e `Síster Correa` são duas pessoas.
- **Use a tag `sender:` só quando o nome não basta:** há mais de um missionário com o mesmo nome (dois Élder Silva, dois Élder Jackson) ou o nome não é igual ao da lista. Copie o identificador de `data/photo-tag-reference.csv`, trocando `missionary:` por `sender:`. Por exemplo, `missionary:e-silva-1999-02` vira `sender:e-silva-1999-02`. A `cortesia` continua sendo o texto do crédito, e a tag vale mais que ela na escolha do missionário.
- **O filtro "Cortesia de"**, na seção Fotos, usa a mesma ligação e se atualiza sozinho.
- **A geração avisa (⚠)** quando a `cortesia` serve para mais de um missionário ou para nenhum. A foto aparece no site mesmo assim, mas sem botão e fora do filtro. Se quem mandou não foi missionário da lista, o aviso pode ser ignorado.
- **Para corrigir de quem é a foto,** mude a `cortesia` (e a tag `sender:`, se houver) e gere o site de novo.
- **Onde fica a ligação:** em `data/fotos.json`, gerado a cada renderização. Por isso ela não aparece em `fotos.csv`. Não edite o `.json`.
- Fotos com `licenca` ou `link` (de outras fontes) não são ligadas a ninguém pela `cortesia`.

### Pessoas nas fotos: permissão, nomes e tags

Fotos já compartilhadas antes (por exemplo, no livro em memória da Síster Woodward, de 2019, ou no grupo da missão no Facebook) podem ser acrescentadas sem pedir nova permissão. Dê a cortesia a quem compartilhou. Para as outras fotos com pessoas, confirme antes de publicar que quem mandou concorda com a publicação. As regras abaixo, sobre nomes, tags e pedidos de retirada, valem para todas.

- **Tags de missionários:** pode marcar com `missionary:`, sem pedir permissão antes, os missionários que já estão na lista do site. O nome aparece embaixo da foto, então marque só quando tiver certeza de quem é. Se a foto for constrangedora ou delicada, pergunte antes ou deixe sem tag.
- **Nomes nas legendas:** só com a permissão da pessoa, mesmo que seja missionário. O Presidente e a Síster Woodward e quem mandou ou compartilhou a foto podem ser citados. Autoridades Gerais e suas esposas também podem ser citadas, sem pedir permissão: "o Élder e a Síster Zwick".
- **Membros, conversos, famílias, crianças e outras pessoas:** não ponha o nome sem permissão. Descreva a cena: "Batismo em Cruzeiro", "Visitando uma família". Líderes locais podem ser citados pelo cargo, sem o nome: "o bispo da Ala Centro".
- **Pedidos de retirada:** atenda logo, sem pedir motivo. Para tirar a foto, apague a linha da planilha **e** o arquivo em `fotos/`. Para tirar só o nome, apague a tag ou o nome da legenda. Depois gere e publique o site de novo. As versões antigas continuam no histórico do Git.

A seção Fotos avisa isso aos visitantes (em `index.qmd`). Se estas regras mudarem, mude o aviso também.

## Nomes e títulos (legendas e histórias)

**Élder** e **Síster** seguidos de um nome são títulos e sempre vão com letra maiúscula, nos dois idiomas: "o Élder Hastings", "a Síster Woodward"; "Elder Hastings", "Sister Woodward". O mesmo vale para **Presidente** e **Irmã/Irmão** antes de um nome ("o Presidente Volmir", "a Irmã Vera"). Sem nome, são palavras comuns: "os élderes", "as síster", "as missionárias", "o presidente do ramo".

Para a esposa do presidente da missão e para as missionárias, o site usa **Síster** em português (não "irmã"), como em "o Presidente e a Síster Woodward".

## Histórias

Cada história é um arquivo **`.json`** bilíngue na pasta **`historias/`**, com o mesmo texto em português e inglês. Para começar uma, copie **`historias/_modelo.json`** com um nome novo, por exemplo `historias/1998-chuva-em-canoas.json`. Arquivos que começam com `_` (o modelo) são ignorados, e outros formatos (`.md`, `.txt`, `.docx`) não entram no site: a geração avisa (⚠) para passá-los para `.json`.

```json
{
  "id": "1998-chuva-em-canoas",
  "author": "Élder Hereth",
  "area": "Canoas",
  "approximateMonth": "1998-03",
  "tags": "area:canoas;missionary:e-hereth-1997-10",
  "languages": {
    "en": { "title": "Rain in Canoas", "paragraphs": ["First paragraph.", "Second paragraph."] },
    "pt-BR": { "title": "Chuva em Canoas", "paragraphs": ["Primeiro parágrafo.", "Segundo parágrafo."] }
  },
  "source": { "adaptationNote": "Adapted from the author's mission journal with light edits." }
}
```

- `id`: igual ao nome do arquivo, sem `.json`. É ele que as fotos usam para se ligar à história (`story:<id>`). Depois de publicada, não mude o `id`: troque só o título.
- `author`: o nome usado na missão (`Élder Hereth`, não o nome completo).
- `area`: como aparece na lista e no topo da história. Se o nome muda de um idioma para outro, ponha a versão em português em `languages.pt-BR.area` (por exemplo `MTC` → `CTM`).
- `approximateMonth`: mês da história (`AAAA-MM`). Ordena a lista e aparece junto do título.
- `tags`: as mesmas tags das fotos (veja acima e `data/photo-tag-reference.csv`). Use a área do quadro, que pode não ser o nome da cidade. Em dezembro de 1997, por exemplo, o Élder Hereth estava na área **Cruzeiro**, em Santa Rosa. Com `area:` a história ganha um botão **Histórias** na janela da área no quadro; com `missionary:`, nos detalhes do missionário.
- `paragraphs`: um item por parágrafo. Aspas dentro do texto vão como `\"` (ou use aspas curvas “ ”).
- `source`: opcional. Quando existe, a história termina com "Adaptado do diário de missão do autor". Se o texto foi adaptado, diga em `adaptationNote` o que foi acrescentado, para que se saiba depois o que é do diário e o que não é.

Se faltar um dos idiomas, a história ainda aparece (no outro idioma), mas a geração avisa (⚠) qual está faltando. Ela também avisa se o `id` não for igual ao nome do arquivo.

**Fotos de uma história:** em `data/fotos.csv`, acrescente `story:<id>` às `tags` da foto, por exemplo `story:silent-night-in-two-languages`. A foto aparece no topo da história, e o visualizador de fotos ganha um link "Ler a história". Uma foto pode estar em mais de uma história. Um `story:` com um id que não existe interrompe a geração.

**Nomes nas histórias:** como nas legendas, só cite pelo nome quem concordou, ou quem já está nos registros da missão no papel de missionário. Os títulos seguem **Nomes e títulos**.

As histórias aparecem na seção **Histórias**: uma lista por ano, da mais antiga para a mais recente, e a história escolhida ao lado (no celular, a lista e depois a história inteira). Cada uma aparece no idioma de quem lê (ou no outro, se só houver um).

O banner "O pedido do Presidente Woodward" e o botão "Mandar uma história" abrem um e-mail para info@ochamado.org com um modelo: título, nome na missão, ano, área, a história e a autorização para publicar. Quando chegar uma (em português ou em inglês), passe-a para um arquivo `.json` como acima, com o texto nos dois idiomas: escreva a tradução do outro idioma, ou peça ajuda para isso, e confira com quem mandou se possível.

## Mensagens dos Woodward (reencontros de 2001 e 2014)

A página **`/woodward/`** traz as mensagens da Síster e do Presidente Woodward nos reencontros de outubro de 2014 e abril de 2001.

- **Abril de 2001:** os textos estão em `woodward/_mensagem-2001-*.md` (o inglês vem de arquivos WordPerfect, e o português é tradução) e os cartões em `woodward/_teasers-2001.md`.

Para 2014:

- O texto de cada mensagem está em **`woodward/_mensagem-sister-woodward.md`** e **`woodward/_mensagem-presidente-woodward.md`**, com um bloco em português e outro em inglês. Pode corrigir à mão; os PDFs de origem (as legendas do vídeo) ficam na mesma pasta.
- Os cartões com resumo e citações, que aparecem na seção Os Woodward da página inicial, estão em **`woodward/_teasers.md`**. Cada citação leva a um trecho da mensagem por um endereço como `/woodward/#mofo`; a lista desses trechos (`TRECHOS`) fica no fim de `woodward/index.qmd`.

## Outras partes do site

- **Busca do site (a lupa):** além do texto das páginas, acha missionários e áreas pelo nome (sem precisar de acentos) e abre a janela de detalhes. A lista fica em `data/busca.json`, gerado a cada renderização a partir dos registros da missão; não precisa de edição.
- **Jornais:** coloque o PDF na pasta **`o-chamado-newsletters/`** com o nome `O Chamado - AAAA-MM.pdf` (por exemplo `O Chamado - 1998-05.pdf`). Ele entra sozinho na seção Jornais no lugar do mês que estava faltando. Uma edição que cobre dois meses leva o último mês no nome, como `O Chamado - 1997-10-11.pdf` (outubro e novembro), e aparece como um só cartão ocupando os dois meses.
- **Reencontros e outros textos da página** (vídeos, descrições, agradecimentos em Sobre) estão escritos diretamente em `index.qmd`, sempre com uma versão em português e outra em inglês.

## Publicar

1. Gere o site: `quarto render`. O terminal mostra `[build-conteudo] N fotos, N histórias` e avisa (⚠) se algum arquivo não existe ou se um mês não foi reconhecido. Uma tag errada ou ambígua interrompe a geração com a lista do que corrigir.
2. Confira localmente, abrindo a pasta `docs/` num servidor (por exemplo `quarto preview`).
3. Faça o commit de tudo, incluindo a pasta `docs/`, e o push para o GitHub. O GitHub Pages publica o site em **ochamado.org** em um ou dois minutos. Se o navegador ainda mostrar a versão antiga, recarregue com Ctrl+F5.

No Windows, se a geração parar com "UNKNOWN: unknown error, open" ou "user-mapped section open", outro programa (o editor ou o antivírus) segurou um arquivo por um instante: rode `quarto render` de novo.

Para verificar a lógica das tags: `node --test scripts/photo-tags.test.mjs`. Para atualizar só os dados, sem gerar o site: `node scripts/build-conteudo.mjs` (depois de `node scripts/build-data.mjs`, se os registros da missão mudaram).
