# Skill "catalogo": installazione

Sostituisce il prodotto indossato in uno scatto di catalogo con quello dello still life, lasciando invariato il resto della foto. Provata finora solo su borse e su Mac.

## Cosa serve
1. App Claude, scheda Code (i file e i comandi girano sul tuo computer).
2. `higgsfield` (CLI) con accesso dal tuo account e il workspace giusto selezionato (facoltativo: `export HIGGSFIELD_WORKSPACE=NomeWorkspace` e lo script controlla prima di generare). Verifica: `higgsfield workspace status`
3. `uv`, che esegue gli script Python e scarica da solo le librerie. Verifica: `uv --version`
4. Connettore Basecamp collegato al tuo account (oppure scarica a mano i tre allegati).

## Installazione
```bash
git clone https://github.com/lucaferrr/catalogo-skill.git ~/.claude/skills/catalogo
```

Poi apri una chat nuova. Se esiste gia' una cartella `~/.claude/skills/catalogo`, spostala prima.

## Aggiornamento
```bash
git -C ~/.claude/skills/catalogo pull
```

## Uso
Apri una chat nella cartella del catalogo e scrivi, per esempio:
"Fai la pagina 70, ecco il to-do: LINK. Autorizzo una generazione."

Ricevi `70.jpg` in 4K e un confronto prima/dopo. Ogni generazione costa circa 2 crediti Higgsfield. La skill non carica su Drive, non scrive su Basecamp e non chiude to-do senza un si' esplicito.

Controlla sempre a occhio logo, metalli, colore e misure prima di consegnare al cliente.
