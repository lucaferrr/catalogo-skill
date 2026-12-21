---
name: catalogo
description: Sostituire il prodotto indossato negli scatti di un catalogo (borse, ma anche scarpe, cinture, occhiali, gioielli, capi e altri accessori) con quello dello still life, lasciando invariato il resto della foto. Usare quando l'utente dice "fai la pagina 65", "vai con la prossima", "correggi il logo della 57", o parla di catalogo, scatto indossato, still life, to-do "modificare pagina NN", Nano Banana / Higgsfield per questo lavoro.
---
# Catalogo: sostituzione del prodotto indossato

Rispondere in italiano, dando del tu, in breve. Leggere `stato.md` per le pagine fatte e aggiornarlo a ogni consegna.

Il metodo e' nato sulle borse (un catalogo di borse): dove si legge "borsa" vale per qualsiasi prodotto. Per prodotti diversi vedi "Altri prodotti" in fondo.

## Una chat nuova per ogni pagina (regola dell'utente, 2026-12-19)
Quando l'utente scrive "vai con la pagina NN" o "vai con la prossima" (o simile):

**Se questa sessione e' stata aperta apposta per quella pagina** (il brief dice "SESSIONE DEDICATA"): lavorarla qui, subito. Non aprire altre sessioni.

**Altrimenti** non lavorarla qui:
1. Scegliere la pagina: quella indicata, oppure per "la prossima" la prima non fatta e non "in corso" in `stato.md`. Se `stato.md` non basta, guardare la lista Basecamp.
2. Segnarla "in corso" in `stato.md`.
3. Aprire la sessione con `mcp__ccd_session__start_session`: `initiation` "user_asked" (la frase dell'utente e' la richiesta), `context` "fresh", titolo "<CLIENTE> - Pagina NN", `name` "pagina-NN", `model` "claude-sonnet-5-5" (regola dell'utente, 2026-12-21, per consumare meno abbonamento). Opus, cioe' senza `model`, solo se l'utente dice che la pagina e' difficile o se una pagina fatta con Sonnet e' stata respinta. Nessun `effort` diverso. Nel `prompt`: "SESSIONE DEDICATA alla pagina NN. Carica la skill `catalogo` e segui il flusso fino alla consegna, generazione compresa.", piu' id del to-do se noto e note dell'utente. In `background`: catalogo, scadenza, regole fisse in breve.
4. La chat nuova compare annidata sotto quella che la apre: se questa e' gia' nella sezione del cliente non serve spostare nulla (lo strumento rifiuta). Altrimenti staccarla con `mcp__ccd_session_mgmt__detach_session` e poi spostarla nella sezione del cliente con `mcp__ccd_sidebar__move_sessions` (cercarla con `mcp__ccd_sidebar__list_sections`).
5. Rispondere in una riga con il link alla chat. Non seguirne l'avanzamento.

La frase dell'utente autorizza **una** generazione (circa 2 crediti) per quella pagina. Per una seconda, chiedere nella chat della pagina. Restano vietati senza un si' esplicito Drive, Basecamp e chiusura dei to-do.
Correzioni a una pagina gia' aperta: si fanno nella sua chat.

## Regole fisse dell'utente
- Higgsfield da CLI, il workspace della tua agenzia, modello `nano_banana_3`, aspect ratio `auto`, 4K, **nessun crop**. Circa 2 crediti a generazione. Niente `--mask`: fallisce.
- **Niente file sparsi nella cartella del cliente** (regola dell'utente, 2026-12-19): tutto cio' che si crea va in `Scratch/` dentro la cartella del cliente (es. `CLIENTE/Scratch/`), creandola se manca. Pagina in `Scratch/pNN/`, consegne (`NN.jpg`, `NN_confronto.jpg`, `NN_finale_4K.png`) in `Scratch/`. Nella cartella principale restano solo le cose dell'utente (es. `Catalogo/`), da non toccare salvo la copia al punto 11 del flusso. Consegna finale **sempre** in `Catalogo/MM-Mese/On_Model/NN/NN.jpg` con i materiali del to-do in `NN/_contributi/` (punto 11), per ogni cliente.
- Ritocchi locali ammessi. Fuori dalla zona del prodotto nessun pixel deve cambiare.
- Una pagina per volta, quando l'utente la chiede. Se serve rigenerare una pagina gia' consegnata, chiedere prima.
- Mai caricare su Drive, scrivere su Basecamp o chiudere to-do senza un si' esplicito. Non ripetere la domanda sul caricamento se l'ha lasciata cadere.
- Se il to-do chiede un taglio (es. 1560x3000) si consegna comunque intero, segnalandolo se taglierebbe il prodotto.

## Flusso
1. **To-do**: usare il link dato dall'utente. Le liste sono enormi: usare `list_todos` con `limit` 1 e `offset`, poi `get_todo`. Leggere colore richiesto, misure, commenti. Allegati: scatto, still life, pagina di catalogo. Scaricarli in `Scratch/pNN/` come `scatto.jpg`, `still.jpg`, `catalogo.png`.
2. **Anteprime**: `prepara.py` crea scatto con griglia, still life e catalogo ridotti. Tutte le coordinate sono nello spazio 1280 px di larghezza.
3. **Misura**, prima di generare: px/cm da testa (vertice-mento circa 22,3 cm), mano alle nocche (circa 7,7 cm), orecchio (circa 6,2 cm). Preferire la parte del corpo alla stessa distanza della borsa; se la borsa e' piu' vicina alla camera aggiungere 3-5%. Tenere conto della rotazione (accorcia la larghezza, non l'altezza). Non copiare l'ingombro della vecchia borsa. Margine circa 8-10%.
3b. **Posa**, prima di generare: scrivere in `posa.md` quattro cose lette dallo scatto, non dallo still life:
   - inclinazione in gradi della borsa originale (base e bordo alto);
   - quale fianco si vede e l'angolo degli spigoli; se lo still life mostra l'altro fianco, specchiarlo;
   - percorso del manico o della tracolla tratto per tratto: dove passa sopra, dove sparisce, dove ricompare, dove si attacca;
   - cosa sta DAVANTI alla borsa: braccio, gomito, mano, capelli, abito.
   La borsa nuova segue inclinazione, prospettiva e sovrapposizioni di quella originale. Mai dritta e frontale solo perche' lo e' lo still life.
4. **Riferimenti** in `up/`, in ordine: 1 scatto (q96, ICC), 2 still life, 3 dettaglio di chiusura/logo, 4 eventuale ritaglio del catalogo per il colore. Se lo still life e' di un altro colore, convertirlo prima (vedi `esempi/ref.py`).
4b. **Guida, obbligatoria** (`up/5_guida.jpg`): scrivere `guida.json` (vedi `esempi/guida.json`) e lanciare `guida.py`. Still life specchiato se serve, ruotato e scalato rigidamente, mai stirato; borsa vecchia tolta; braccia, mani e capelli rimessi sopra con `davanti`. Guardare `c_guida.jpg` e confrontarla con `posa.md`: se la posa e' sbagliata qui, lo sara' anche nella generazione, quindi correggerla prima di spendere crediti. Se lo scatto ha gia' la stessa borsa in un altro colore, usare come guida quella ricolorata sul posto. Se la borsa e' inclinata, correggere gia' qui anche l'apertura: cade con la gravita', non come nello still life appeso dritto.
5. **Prompt** in `prompt.txt`, in inglese: copiare `esempi/prompt_modello.txt` e compilare tutti i campi `{{...}}` (`genera.sh` si ferma se ne restano). `esempi/prompt.txt` e' di una borsa precisa: guardarlo per il livello di dettaglio, non copiarne misure, colori o pezzi. "Image N" e' l'ordine alfabetico dei file in `up/`: se l'immagine 4 non serve, togliere la sua frase, salvare la guida come `up/4_guida.jpg` (campo `uscita`) e scrivere Image 4 al posto di Image 5 in tutto il prompt.
6. **Genera**: `bash genera.sh grezza` dentro `Scratch/pNN/` (timeout 10 minuti). Guardare `p_grezza.jpg`.
   Se la misura e' sbagliata: costruire una traccia con la borsa incollata alla scala giusta e usarla come immagine 1 (`esempi/traccia.py`).
7. **Monta**: scrivere `maschera.json`, poi `componi.py`. **Usare sempre `componi.py`, non riscrivere il montaggio da capo**: se serve un pezzo in piu' di maschera, aggiungere un poligono o una linea in `maschera.json`. Lo script allinea con SIFT e usa ECC solo come rifinitura (sulla 57 ECC da solo aveva sbagliato); stampa lo scarto e avvisa se l'allineamento e' dubbio. Riempie i poligoni uno per volta (sulla 57 uno script riscritto li passava insieme e le zone sovrapposte si annullavano, lasciando un buco). Attesi scarto basso, nessun avviso e 0 pixel diversi fuori maschera. La maschera deve coprire vecchia borsa, vecchi manici e nuova borsa con margine: se il bordo di un manico esce sfumato, allargarla.
8. **Controlla la misura sul finale, su tutti i pezzi** (2026-12-21: sulla 57 era giusto il corpo ma la tracolla era lunga il 10-12% e l'ha vista l'utente). Scrivere nel messaggio una tabellina still life / finale, in cm, per: larghezza e altezza del corpo, lunghezza della tracolla o del manico (dall'attacco al punto piu' alto), larghezza della tracolla, logo (scritta piccola rispetto al marchio). Larghezza della borsa in px (spazio 1280) diviso px/cm misurati sulla testa (vertice-mento circa 22,3 cm). Sulla 73 una stima a occhio di 16 px/cm era sbagliata (erano 13,5): la borsa e' uscita +30% e la referente l'ha notato. Se lo scarto supera circa il 10%, rifare.
   **Controlla pezzo per pezzo**, uno zoom per ciascuno, e nominarli nel messaggio come spuntati: corpo, chiusura e logo, ogni attacco della tracolla (anelli, fibbie, passanti), tutta la tracolla fino alla spalla, lembi e pattine (sulla 76 mancava un lembo staccato della tracolla ed era stato detto "pulita"). Poi: bordi, tessuto ricostruito, bottoni o metalli inventati, granelli chiari, cuciture del colore giusto, colore contro il campione del catalogo, misura.
8b. **Blocco posa**: confrontare `c_full.jpg` con lo scatto originale. NON consegnare se anche uno solo e' vero:
   - il manico o la tracolla e' interrotto, finisce nel nulla, o passa davanti a un braccio o a una mano che prima lo copriva;
   - la borsa copre braccio, gomito, mano o capelli che prima la coprivano;
   - inclinazione o fianco visibile diversi dall'originale;
   - mancano le ombre di contatto, o i pezzi hanno toni diversi tra loro: sembra incollata.
   In questi casi correggere la guida e chiedere il permesso di rigenerare. Non ridisegnare in locale: si vede. `componi.py` non segnala questi errori, ECC e pixel possono essere perfetti con una posa sbagliata.
9. **Logo, sempre**: confrontarlo ingrandito con lo still life. Lettere giuste, larghezza e altezza della scritta piccola (la citta') rispetto al marchio, centratura. Il modello tende a fare la scritta piccola (la citta') troppo grande o illeggibile. Correggere riducendo la scritta generata (`esempi/logo.py`) o trapiantando quella vera (`esempi/logo_targhetta.py`). Un timbro con riflessi non si trapianta bene: usare le lettere generate.
10. **Consegna**: `esporta.py` scrive `NN.jpg` (q97, 4:4:4, 300 dpi, ICC), PNG senza perdita e confronto. Il confronto (richiesta dell'utente, 2026-12-21) ha tre colonne, originale | generazione grezza | finale: sopra le foto intere con un riquadro rosso, sotto la borsa ingrandita nello stesso riquadro. **Per una correzione** di una pagina gia' consegnata la prima colonna e' la versione consegnata prima (es. la 57 con la tracolla lunga), non lo scatto originale: si confronta prima / grezza nuova / dopo. Serve `grezza.png` nella cartella della pagina: se manca, il confronto esce a due colonne e va detto all'utente. Inviare JPG e confronto con SendUserFile. Riportare crediti spesi, misura stimata, ritocchi, dubbi per la referente.

11. **Copia nell'archivio dell'utente** (regola dell'utente, 2026-12-19, ribadita il 2026-12-21: **uguale per tutti i clienti e tutte le pagine**). Oltre a `Scratch/`, ogni pagina va copiata nella cartella del mese del cliente:

    ```
    <CLIENTE>/Catalogo/MM-Mese/On_Model/NN/          es. CLIENTE/Catalogo/12-Dicembre/On_Model/74/
    ├── NN.jpg                                       l'output: es. 74/74.jpg, copia identica dell'export
    └── _contributi/                                 i materiali scaricati dal to-do
        ├── <nome originale dello scatto>            es. "PAG 74.jpg"
        └── <nome originale dello still life>        es. "PAGINA 74 - 1BG645 NATURALE.jpg"
    ```

    Nomi e regole:
    - **Cartella** = numero di pagina, senza zeri davanti e senza parole: `74`, non `074` ne' `PAG 74`. Mese = `MM-Mese` col nome in italiano e maiuscola (`12-Dicembre`, `01-Gennaio`). Creare le cartelle mancanti.
    - **Output** = `NN.jpg` (q97, 4:4:4, 300 dpi, ICC sRGB), un solo file. Il PNG 4K e il confronto restano in `Scratch/`.
    - **Correzioni** a una pagina gia' copiata: **mai sovrascrivere `NN.jpg`**, perche' l'utente lo rifinisce e lo taglia in Photoshop. Salvare accanto `NN_<cosa>.jpg` (es. `51_tracolla.jpg`, `57_logo.jpg`), partendo dalla versione che c'e' in quella cartella, e chiedere prima di sostituire.
    - **`_contributi/`** = solo i file scaricati dal to-do (scatto e still life), **con il nome originale dell'allegato Basecamp**, mai rinominati in `scatto.jpg` o `still.jpg` (quei nomi servono solo in `Scratch/pNN/`). Niente pagina di catalogo, file di lavoro, maschere o guide.
    - Copiare con `cp -n`. Gli altri file gia' presenti nella cartella (screenshot, PNG, versioni dell'utente) sono suoi: non toccarli, non spostarli, non rinominarli.
    - Alla fine dirlo all'utente con il percorso, es. `Catalogo/12-Dicembre/On_Model/74/74.jpg`.

## Script (in `scripts/`, eseguire con `uv run -q --with pillow --with opencv-python-headless --with numpy python`)
- `prepara.py` nella cartella della pagina
- `guida.py` legge `guida.json`, `scatto.jpg`, `still.jpg`; scrive `up/5_guida.jpg` e `c_guida.jpg`. Coordinate dello still life in spazio 1068 px (`p_still.jpg`), dello scatto in spazio 1280 px. `angolo` positivo = orario
- `genera.sh NOME` (si ferma se mancano guida o campi del prompt; `SENZA_GUIDA=1` solo con l'ok dell'utente)
- `componi.py` legge `scatto.jpg`, `grezza.png`, `maschera.json`; scrive `comp.png`, `orig4k.png`, `mask.png`, `c_full.jpg`, gli zoom e `c_foglio.jpg` (tutti gli zoom in un'immagine)
- `esporta.py NN [file.png]` scrive nella cartella superiore, cioe' `Scratch/`

`maschera.json`: `{"poligoni": [[[x,y],...]], "linee": [{"punti": [[x,y],...], "spessore": 32}], "zoom": {"borsa": [x0,y0,x1,y1]}}`. Vedi `esempi/maschera.json`.

## Non sovrascrivere mai
Nessun file esistente si sovrascrive, nemmeno i propri in `Scratch/`: nuove versioni con suffisso (`_v2`, `_tracolla`, ...) e `cp -n`. Il 2026-12-21 lo zip della skill v1 era stato sovrascritto per errore. Prima di lavorare su una pagina guardare data e dimensioni dei file dell'utente in `Catalogo/`: se sono cambiati (es. ritocchi in Photoshop), dirlo e partire dalla versione giusta.

## Messaggi
Corti, scritti una volta sola (non ripetere lo stesso testo prima e dopo le immagini). In fondo: fatto / da decidere.

## Risparmio (regola dell'utente, 2026-12-21: una pagina non deve pesare piu' di circa l'1-1,5% del limite settimanale)
Prima del 2026-12-21 una pagina normale costava circa il 2% della settimana, una difficile 4-8%: quasi tutto in giri di post-produzione e immagini guardate in grande.
- **Tetto di consumo**: a inizio pagina leggere la percentuale settimanale con `mcp__ccd_session_mgmt__get_usage` e annotarla. Prima di ogni nuovo giro di ritocco rileggerla: se la pagina ha gia' consumato piu' di 1,5 punti, fermarsi, dire a che punto e' e chiedere se continuare.
- **Tetto ai ritocchi locali**: al massimo due tentativi per lo stesso difetto. Se non basta, fermarsi e proporre una rigenerazione con guida corretta (circa 2 crediti Higgsfield, che di solito costano meno di altri giri).
- **Immagini**: per il controllo guardare `c_foglio.jpg` (tutti gli zoom prima/dopo in un'unica immagine, la fa `componi.py`) invece dei singoli `c_*.jpg`. Aprire a piena risoluzione solo il dettaglio dubbio, ritagliato. Le anteprime per le misure a mezza risoluzione.
- Scrivere pochi passaggi e raggruppare i comandi in uno solo; non rileggere gli esempi se non servono; non rifare uno script da capo se basta cambiare un numero.

## Errori gia' visti
- Misurare anche tracolla e manici contro lo still life, non solo il corpo. Separare la pelle dall'ombra sul tessuto, che falsa la larghezza.
- Confrontare da vicino fibbie, passanti e bottoni. Se escono sbagliati, si possono trapiantare dallo still life (`esempi/ritocchi_metalli_colore.py`).
- Gli script in `esempi/` hanno coordinate di una pagina precisa: adattarli, non eseguirli cosi' come sono.
- Non sostituire ne' ridisegnare in locale trama, cuciture e bordi: si vede che sono disegnati. Se la forma e' sbagliata, rigenerare.
- Se la guida sembra disegnata, dire nel prompt che vale solo per la posa e chiedere realismo fotografico (blocco PHOTOGRAPHIC REALISM).
- Nella guida non incollare il logo con la pelle attorno: il modello ricopia il rettangolo.
- Confrontare sempre la grana della pelle o del camoscio con lo still life: il modello tende a farla troppo grossa.
- Controllare i resti dei vecchi manici e della vecchia tracolla, anche sotto il gomito.
- A volte il modello ignora la guida e tiene la misura della borsa vecchia: rimisurare sulla grezza.

## Altri prodotti (non ancora provati: controllare con piu' attenzione)
- Adattare nel prompt i blocchi BAG e STRAPS/HANDLE al prodotto: forma, materiali, chiusure, suola, fibbia, lenti, cio' che non c'e'.
- Misura: usare la parte del corpo a contatto col prodotto (piede per le scarpe, vita per le cinture, viso per gli occhiali, mano o polso per i gioielli).
- Maschera: comprendere vecchio e nuovo prodotto con le ombre a contatto; pelle e dita vicine vanno confrontate con l'originale.
- Con occhiali e gioielli vicino al viso, il volto non deve cambiare: maschera stretta.
- Prodotti in coppia: controllare che destro e sinistro siano coerenti.
- A lavoro riuscito, aggiungere qui cio' che si e' imparato.
