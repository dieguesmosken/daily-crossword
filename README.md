# Teyo Daily Crossword — site público

Site estático do jogo diário de palavras cruzadas do Teyo. Um puzzle novo
todo dia, em português e em inglês. Cada visitante joga sozinho no navegador;
o progresso fica salvo localmente (localStorage) e os dados compartilhados
(contagem de resolves e ranking dos mais rápidos) vão para o Firestore
quando ele estiver configurado.

O jogo diário com progresso salvo na conta do Teyo continua no Space
"Teyo daily crossword" — este site é só a versão pública e estática.

## Estrutura

```
.
├── index.html           # o site inteiro (sem build step)
├── firebase-config.js   # config do Firebase — PLACEHOLDER até criar o projeto
├── data/
│   ├── index.json       # manifesto: datas disponíveis e idiomas
│   ├── 2026-12-08-pt.json
│   └── 2026-12-08-en.json
└── tools/
    └── validate_puzzle.py   # validador de grade (mesmas regras do Space)
```

### Formato dos puzzles (`data/AAAA-MM-DD-pt|en.json`)

```json
{
  "date": "2026-12-08",
  "no": 1,
  "level": "medium",
  "lang": "pt",
  "theme_line": "Título do tema do dia",
  "words": [
    { "w": "PALAVRA", "r": 0, "c": 8, "d": "D", "num": 1, "clue": "Pista..." }
  ]
}
```

- `d`: `"A"` (horizontal) ou `"D"` (vertical); `r`/`c` são linha/coluna
  inicial (0–14); `num` é o número da palavra em ordem de leitura.
- **As respostas vivem só dentro dos JSONs de `data/`.** Nunca coloque
  respostas em README, comentários ou no HTML.

## Adicionar o puzzle de um novo dia

1. Gere o puzzle (grade 15×15) nos dois idiomas, com o mesmo tema.
2. Valide com o script — ele recusa grades inválidas:
   `python3 tools/validate_puzzle.py novo.json -o data/AAAA-MM-DD-pt.json`
3. Adicione a data em `data/index.json`.
4. Faça commit e push. O GitHub Pages publica sozinho.

O validador aplica as mesmas regras do Space: toda sequência de 2+ letras
é exatamente uma resposta, cruzamentos conferem, grade toda conectada e
numeração em ordem de leitura.

## O que falta para ir ao ar

1. **Criar o repositório público `daily-crossword`** no GitHub
   (a criação pela integração foi bloqueada — criar à mão em
   github.com/new, público, sem README inicial).
2. **Dar push** deste diretório para o repo (branch `main`).
3. **Ativar o GitHub Pages**: Settings → Pages → Deploy from a branch →
   branch `main`, pasta `/ (root)`. O site fica em
   `https://dieguesmosken.github.io/daily-crossword/`.
4. **Criar o projeto Firebase** (https://console.firebase.google.com):
   criar o projeto, o app Web e o banco Firestore em modo de produção.
5. **Colar a config** em `firebase-config.js` (substituir os placeholders).
6. **Regras do Firestore** (exemplo — leitura pública, escrita só nas
   coleções do jogo):
   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /stats/{doc} {
         allow read: if true;
         allow write: if true; // contador de resolves via transação
       }
       match /leaderboard/{doc} {
         allow read: if true;
         allow write: if true; // entradas do ranking via transação
       }
     }
   }
   ```
   Aperte as regras depois (por exemplo, validar tamanho dos campos com
   `request.resource.data`), antes de divulgar o link.

Sem os passos 4–6 o site funciona normalmente no modo só-local: o jogo
completo funciona e só o ranking compartilhado fica oculto.
