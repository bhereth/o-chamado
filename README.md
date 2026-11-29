# o-chamado

O Chamado da Missão Brasil Porto Alegre Norte -- Repo do Arlan e Sally Woodward e os 515 missionários que serviram com eles durante 1997-2000.

O site é publicado em **[ochamado.org](https://ochamado.org/)** a partir da pasta `docs/`, gerada pelo [Quarto](https://quarto.org/) a partir de `index.qmd` e `woodward/index.qmd`.

- **Adicionar fotos, histórias e jornais:** veja **[COMO-ADICIONAR-FOTOS-E-HISTORIAS.md](COMO-ADICIONAR-FOTOS-E-HISTORIAS.md)**.
- **Gerar e publicar:** `quarto render`, depois commit e push (incluindo `docs/`). O GitHub Pages atualiza o site em um ou dois minutos.

| pasta / arquivo | o que guarda |
|---|---|
| `fotos/` + `data/fotos.csv` | fotos dos missionários e suas legendas e tags |
| `historias/` | histórias, uma por arquivo `.json` bilíngue; `_modelo.json` é o modelo |
| `woodward/` | mensagens dos Woodward no reencontro de 2014 (página `/woodward/`) |
| `o-chamado-newsletters/` | os jornais da missão em PDF |
| `images/` | imagens do próprio site (mapas, quadro do presidente, Templo, Woodward) |
| `data/`, `scripts/` | registros da missão e os programas que montam os dados do site |
