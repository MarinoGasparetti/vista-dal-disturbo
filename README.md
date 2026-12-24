# Un occhio che impara a vedere togliendo il disturbo

Un occhio scritto in numpy per mini PC. Riceve i fotogrammi di una videocamera, li sporca con un disturbo e impara a rifarli puliti, mentre guarda. Non salva pesi e non usa reti già addestrate: a ogni avvio rinasce da zero. Non è un classificatore: non ha etichette, e si giudica guardando l'immagine che rifà e i neuroni che si accendono.

La domanda era: si può far nascere una vista dal vivo su processori comuni, in modo che ogni macchina in più renda il lavoro più fine? Qui ci sono i cinque tentativi fatti, il codice dell'ultimo e il meccanismo che divide il lavoro fra le macchine, chiamato «concentrazione». L'ultimo tentativo è una tecnica classica: un autoencoder convoluzionale a vincitore unico, che toglie il rumore. Le strade chiuse ci sono tutte, con i loro numeri.

Fatto fra il 21 e il 23 dicembre 2026.

![Schema dell'occhio: matrice vista, disturbo, rete, vincitori, matrice rifatta, studio](figure/schema-occhio.svg)

## Parole usate

| Parola | Vuol dire |
|---|---|
| corpo | uno dei mini PC |
| testa | il computer che coordina i corpi: taglia il fotogramma, lo distribuisce, rimette insieme i pezzi |
| filo | thread |
| scheda, grafica | la grafica integrata nel processore, usata per calcolare |
| fotogramma | un'immagine della videocamera, 320 × 240 pixel in grigi |
| matrice | un pezzo di fotogramma dato a un corpo, sempre ridotto a 40 × 30 numeri |
| mappa | un tipo di neurone: lo stesso piccolo disegno cercato in ogni posto. Sono 32 per corpo |
| vincitore | in ogni mappa e in ogni zona di 10 × 10 pixel, il solo neurone che resta acceso: il più forte |
| pezzo | il quadretto 25 × 25 che una mappa disegna dove ha vinto |
| codice | forza e posto dei vincitori: l'immagine rifatta nasce solo da lì |
| disturbo | rumore a caso sommato all'immagine prima di guardarla |
| errore | differenza media fra immagine rifatta e immagine vista, in livelli di grigio su 255 |
| passo di studio | una correzione dei pesi su un lotto di 8 matrici |
| «cosa» e «dove» | l'identità di una forma e il suo posto nell'immagine |
| concentrazione | il modo di dividere il fotogramma fra i corpi: matrici più fitte dove l'entropia è più alta |

I corpi sono mini PC con Linux, Python e numpy, senza torch. Quelli usati per l'occhio sono dello stesso gruppo: dove le note ne scrivono il modello, Core i7-6700T con grafica HD 530. La pagina con la videocamera gira nel browser di un portatile, qui «il Mac». Le misure dei corpi stanno nel repository `mini-pc-misure-cpu-igpu`.

## In breve

| Domanda | Risposta |
|---|---|
| L'occhio impara a rifare quello che vede? | Sì. Sulla videocamera, con due corpi, l'errore scende da 4,66 a 1,31 livelli su 255 in 12 minuti. |
| Il disturbo scende da solo? | Sì: parte da 255 livelli e segue l'errore. Nella stessa corsa da 8,5 a 2,0 in 16 minuti. |
| Riconosce una forma in un altro posto? | Sul Mac 97% di somiglianza, contro 50–52% per un'altra forma. Sul corpo, dopo 7 minuti, 88–94% contro 68%. |
| E in un'altra misura? | Meno: 88%. |
| Quanto è veloce un corpo? | Con zone da 10 pixel: 11 fotogrammi e 5,6 passi di studio al secondo. Con zone da 20, meno nitide: 17 e 12. |
| La grafica integrata serve? | Sì, nello studio: secondo strato e vincitori in 18,6 ms contro 49,1. |
| Più corpi danno più definizione? | A fette uguali quasi no: 5,08 contro 5,40, con venti volte lo studio. Con la concentrazione 4,58 a 10 minuti, e corpi più pari fra loro (altra scena). |
| Ha imparato a vedere, o ha imparato la stanza? | La stanza. Su immagini naturali mai viste va come un grigio solo. Sulle forme mai viste va meglio: 5,8–13,7 contro 42,6–57,8. |
| Toglie un rumore forte da un'immagine nuova? | No: esce peggio di come entra (quadrato: da 10,2 a 20,0). |

## I risultati, uno per uno

### 1. Cinque tentativi, e alla fine una rete classica

![Linea del tempo dei cinque tentativi con l'esito](figure/tentativi.svg)

I primi quattro tentativi cercavano una vista fatta di meccaniche nuove. Il primo era un catalogo di forme con regole scritte a mano. Dal secondo al quarto i neuroni imparavano da soli, ma restavano legati al posto (02 e 03) oppure vedevano solo gli 8 pixel vicini (04). Il quinto ha lasciato le meccaniche nuove e ha preso una rete classica. È quello che è rimasto.

### 2. Il «cosa» deve stare sopra il «dove»

La prova è sempre la stessa: 3 forme × 4 posti × 2 misure, disegnate dalla pagina. L'occhio non sa quale forma vede. Si guarda se il codice di una forma somiglia più alla stessa forma in un altro posto, o a un'altra forma nello stesso posto.

![Somiglianza del codice: stessa forma altrove contro altra forma nello stesso posto](figure/identita-dove.svg)

In `02_neuroni` e `03_reticolo` vince il posto: ogni neurone guarda pixel fissi. In `04_occhi` i legami sono condivisi in tutta l'immagine, e per la prima volta la stessa forma altrove somiglia di più. In `05_classico`, sul corpo, a 7 minuti la somiglianza con l'altra forma stava ancora scendendo. Va detto che l'indipendenza dal posto viene dalla struttura (convoluzione più vincitore): non emerge. Emergono i pezzi.

### 3. La rete

Autoencoder convoluzionale a vincitore unico (Makhzani e Frey, 2015), con retropropagazione e Adam. È scritto a mano in numpy perché sui corpi non c'è torch. Le pendenze sono state confrontate con torch sul Mac: uguali fino a 1e-8, stessi vincitori, stessa immagine. I numeri scelti a mano sono quelli di ogni rete classica: 32 mappe, pezzo 25, zona 10, lotto 8, 256 ricordi, passo 0,001.

Sul Mac, a forma ferma, l'errore scende nei quattro quarti della corsa: 2,7 → 2,0 → 1,7 → 1,5. Su immagini naturali fa 10–12 dove un grigio solo farebbe 20–36; con zone da 10 pixel fa 6–7, ma il passo sul corpo costa 2,5 volte.

### 4. Partire dal disturbo

La rete riceve l'immagine sporcata e deve rifare quella pulita: è un autoencoder che toglie il rumore (Vincent, 2008). Di proprio c'è solo come si sceglie il rumore. Parte dal massimo, tutta la scala dei grigi, e poi vale quanto l'errore dell'ultimo passo di studio: scende mentre l'occhio impara, risale se la scena cambia. Nessun calendario. Anche il fotogramma dal vivo è visto col disturbo.

![Errore e disturbo nei primi 16 minuti di vita](figure/disturbo-scende.svg)

La figura è una corsa con due corpi sulla videocamera. Rispetto alla stessa rete senza disturbo, sulle forme cambia poco: stessa forma altrove 97% (98% senza), altra forma 58–62% (54–57%), errore 2,1 (1,9). Il margine è un filo più stretto.

Poi il disturbo è stato legato alla sola parte rumorosa dell'errore: la mediana dell'errore assoluto diviso 0,6745. Parte più in fretta e accende più mappe (28 contro 23), ma dai 4 minuti l'errore resta a 2,0 dove prima scendeva a 1,47. Esito misto, una corsa sola. È la forma rimasta nel codice.

### 5. Vedere e studiare insieme

Il fotogramma che arriva riceve subito risposta, senza studio. Un filo a parte studia senza sosta: una matrice appena vista più 7 ricordi presi a caso. I ricordi sono 256, scelti in modo uniforme su tutta la vita (campionamento a serbatoio).

Un corpo, dal vivo: 17–19 fotogrammi e 12 passi di studio al secondo con zone da 20 pixel. Con zone da 10, a 100 secondi dalla nascita, l'errore sulla videocamera è 2,9–3,1 invece di 4,3–5, e il corpo fa 11 fotogrammi e 5,6 passi al secondo.

La grafica integrata fa il secondo strato e i vincitori dentro il filo di studio: 18,6 ms contro 49,1 del processore, stessi vincitori al 100%. Dal vivo, su due corpi, i passi di studio passano da 11,8 e 10,9 a 16,1 e 13,6 al secondo. Sul passo intero nel caso peggiore il guadagno è piccolo: 228 ms contro 275.

### 6. Più corpi: la concentrazione

Due modi di usare più corpi sono stati provati e lasciati (vedi sotto): reti intere in gara, e fette uguali. Un terzo, due corpi che studiano ognuno su ciò che l'altro non ha spiegato, a 4 minuti non dava niente (2,80 contro 2,56) e a 10 minuti sì (1,31 contro 1,82, scene diverse).

Quello rimasto è la concentrazione. È un albero a quattro rami (quadtree) guidato dall'entropia: una tecnica nota, qui usata per decidere dove mandare i corpi.

![Schema della concentrazione: albero diviso per entropia, matrici date ai corpi](figure/concentrazione.svg)

Ogni corpo riceve fino a 8 matrici: ogni corpo in più permette altri tagli, quindi matrici più piccole dove l'immagine è ricca. Con 3 corpi, a 10 minuti di vita: errore 4,58, in media 1,3 matrici grosse, 7,3 medie e 13,3 fini, 32–41 passi di studio al secondo per corpo. Giudizio a occhio: la definizione è aumentata e le matrici fini vanno dove serve.

![Errore corpo per corpo: fette uguali contro concentrazione](figure/corpi-in-piu.svg)

Le due corse hanno scene diverse: 4,58 contro 5,22 non vale come misura. Quello che si vede è che con le fette il corpo di mezzo resta indietro pur studiando più di tutti, e con la concentrazione i tre corpi sono molto più pari.

### 7. Copia o comprensione?

Dopo 20 minuti sulla videocamera, a due corpi sono state mandate immagini mai viste. Il solo rumore non lo sanno rifare (59,6, come un grigio): quindi non copiano. Le forme le rifanno abbastanza (cerchio 5,8 contro 42,6 di un grigio). Le immagini naturali no: 25,4–35,9 contro 27,4–28,6. E un'immagine sporcata con rumore 25 esce peggio di come entra. L'occhio ha imparato la sua stanza. Il disturbo con cui studiava era sceso a 1,3–1,5 livelli: troppo poco per insegnare a togliere un rumore forte.

## Cosa non ha funzionato

| Strada | Numero | Cosa insegna |
|---|---|---|
| Catalogo di forme con regole scritte a mano (`01_forme`) | errore 5,6 (prima 14,2); circa 21.000 forme per corpo, in crescita | Ricorda, non vede. È un dizionario di pezzetti (quantizzazione vettoriale) |
| Cercare ogni forma anche spostata, 81 posizioni | calcolo 80 volte più pesante; a occhio peggio | Su tante posizioni il minimo passa la soglia per caso |
| Quadretti sovrapposti di mezzo lato | 4.661 quadretti invece di 1.200 | Sfocato: una media di forme non è mai più nitida di loro |
| Neuroni che guardano pixel fissi (`02_neuroni`) | forme spostate: stessa forma 1–27%, altre 2–29% | Un neurone legato a un posto vede solo i suoi pixel |
| Neuroni che si fissano dopo una sola esperienza | 532 nati in 4.352 fotogrammi; stessa forma 0–17% | Album di foto, crescita senza fine |
| Lo stesso neurone provato a ogni misura | errore 20, meno di 1 fotogramma al secondo | Un neurone spiegava tutto: identità 100% senza significato |
| Neuroni di 02 sulla videocamera | 855 fotogrammi su 856 con un neurone solo; col rimedio, errore 35 | Copia diretta dell'immagine |
| Prezzo che si accumula nel tempo (cinque varianti prima di `03_reticolo`) | legami da 0,37 a 1,8 e oltre; errore fermo a 18–26; prezzo fino a 131.071 | Ciò che si accumula su un vincolo impossibile cresce senza limite |
| Rumore misurato come media del cambiamento | errore 3,7–4,8, contro 0,34–0,48 con la mediana | Dove qualcosa si muove la soglia si allarga, e lì non si guarda più |
| Un neurone per pixel (`03_reticolo`) | stessa forma altrove 0–6% | Stabile e preciso, ma ogni neurone appartiene a un posto |
| Tipi di neurone con lo stato libero | nascono 300–400 tipi | Uno stato libero si adatta a tutto: «cosa» uguale a «dove» |
| Codice letto da chi si accende con chi (PPMI) | 97% contro 88%; col rumore 96% contro 94% | Sommare le righe spalma tutto sui tipi comuni |
| `04_occhi` col rumore di una videocamera | 83% contro 77% | Un tipo vede solo 8 vicini: il margine si stringe |
| Un vincitore per mappa in tutta l'immagine | errore 15–27 dove un grigio solo fa 35 | Troppo pochi pezzi per il mondo vero: servono le zone |
| Ricordi solo fra i più recenti | errore da 3,1 a 4,8 | Dimentica ciò che non vede da poco |
| Tre fili di studio sullo stesso corpo | errore 20, mappe accese da 20 a 3 | I fili si sovrascrivono i pesi. Un filo solo |
| Autoencoder senza vincitori | stessa forma 17–27%, altra da −10% a 2% | Ricostruisce (errore 0,3) ma il codice è uguale per tutto |
| Lentezza e contrasto nel tempo sul codice | 28–33% contro 17–20%; errore 26 | La ricostruzione crolla |
| Copia a finestre del secondo strato tutta insieme | 76 ms su 115 a passo; a blocchi 63 ms in tutto | Copiare a blocchi contigui |
| Zone coperte durante lo studio | forme mai viste: da 5,8–13,7 a 22,8–38,0; dal vivo 5,4 invece di 1,3–2,0 | Peggio su tutto. Due cambi insieme, cause non separate |
| Scambio delle scoperte fra corpi | imitazione fino a −614%, disturbo a 1e13, corpi caduti | Su scene lisce i minimi quadrati danno pesi enormi (448 contro 0,1) |
| Ogni corpo esplora un'ipotesi sua, si mostra il migliore | 2,74 da solo; 2,72 / 2,70 / 2,71 in tre | Nessun guadagno: gli altri corpi non collaborano. Serve differenziazione |
| Fette verticali uguali, una per corpo | 5,08 contro 5,40 a 20 minuti, con 143.303 passi contro 7.038 | Lo studio in più non diventa definizione. Giunture visibili |
| Fette a risoluzione doppia | letta solo a 2,9 minuti: 6,70 | Prova non conclusa, nessun giudizio |
| Un corpo per lo sfondo più finestre sui particolari | nessun numero: scartata prima di scriverla | Non due lavori diversi: lo stesso lavoro, più fitto dove serve |
| Albero che parte da 4 quadranti | stessa forma 812 volte su 845 | Solo 2 tagli possibili: a occhio, regioni fisse |

## Regole che ne escono

- **Il posto si toglie con la struttura.** Neuroni legati a un pixel riconoscono il posto, non la forma. Servono legami condivisi in tutta l'immagine.
- **Niente che si accumula.** Prezzi, soglie e disturbo si ricalcolano dal presente; ciò che si accumula esplode.
- **Il rumore si misura con la mediana**, non con la media: il movimento occupa pochi pixel e non deve allargare la soglia.
- **Un filo solo che studia, ricordi presi da tutta la vita.**
- **Il giudizio si dà dopo almeno 10 minuti di vita**, non a 4.
- **Più corpi non sono copie in gara né parti uguali**: il lavoro va dove c'è entropia.
- **Una modifica per volta.**

L'udito, costruito dopo, è nel repository `udito-a-neuroni`; il collegamento fra vista e udito in `elettrodi-vista-udito`.

## Limiti

- Quasi ogni numero è una corsa sola. Con la videocamera le scene non si ripetono: i confronti fra corse sono indicativi.
- Il verdetto finale è un giudizio a occhio. Non c'è una misura che lo sostituisca.
- La sonda del punto 7 è stata fatta prima della concentrazione e non rifatta dopo.
- La concentrazione è provata solo con 3 corpi. Che ogni corpo in più renda il lavoro più fine viene da come è fatto l'albero: oltre 3 corpi non è misurato. Dal codice, con 8 corpi le matrici sono 64, tutte fini.
- Le 8 matrici per corpo sono scelte a mano: dovrebbe darle la velocità del corpo.
- Ai bordi delle matrici non c'è margine: giunture. L'albero si rifà a ogni fotogramma e i bordi possono ballare. Il rumore della videocamera alza l'entropia delle matrici fini.
- Sui corpi con grafica HD 4600 la rete non è stata provata. Se la scheda non si apre il filo di studio muore e i passi restano a 0.
- Mappe che non si accendono: sulla videocamera 14 su 32, poi 6 dopo un cambio di scena. Causa non trovata. Il numero di mappe è fisso.
- Stessa forma in un'altra misura: 88%. La variazione nel tempo non è mai stata misurata.
- Dalla cartella finale è stata verificata la catena (22 matrici, nessun errore). Dell'immagine con la videocamera vera le note non riportano numeri.

## Cosa c'è qui

| File | Contenuto |
|---|---|
| [risultati.md](risultati.md) | tutte le tabelle, tentativo per tentativo |
| `occhio/rete.py` | la rete: due strati, vincitori, pezzi, pendenze, Adam |
| `occhio/corpo.py` | il corpo: risponde al fotogramma, studia in un filo a parte, tiene i ricordi, regola il disturbo |
| `occhio/albero.py` | la concentrazione: entropia e albero a quattro rami |
| `occhio/testa.py` | la testa: fa l'albero, dà le matrici ai corpi, incolla le risposte |
| `occhio/scheda.py`, `occhio/programmi.py` | la grafica integrata senza schermo e i due programmi di calcolo (strato, vincitori) |
| `occhio/index.html`, `occhio/serve.py` | la pagina con la videocamera e il ponte verso la testa |
| `occhio/avvia.py`, `occhio/lancio.py` | accensione sulla flotta, dal portatile e dalla testa |
| `tentativi/01_forme` | catalogo di forme. Chiuso: ricorda, non vede |
| `tentativi/02_neuroni` | neuroni che nascono dalla differenza. Sospeso: riconosce il posto, non la forma |
| `tentativi/03_reticolo` | un neurone per pixel. Stabile, legato al posto |
| `tentativi/04_occhi` | tipi di neurone condivisi. Prima identità sopra il «dove» |
| `tentativi/05_classico` | la rete classica con le forme di prova e le misure, com'era prima del riordino finale |
| `tentativi/avvia.py`, `lancio.py`, `serve.py` | gli stessi tre di `occhio/`, col nome del tentativo come argomento |
| `figure/genera.py` | rifà le figure dai numeri |

Nei tentativi non ci sono doppioni: `scheda.py` di 03, 04 e 05, e `rete.py`, `programmi.py`, `albero.py` di 05 sono quelli di `occhio/`; `testa.py` di 04 è quello di 03. Per lanciare un tentativo vanno copiati nella sua cartella.

## Come rifare le prove

Servono: corpi con Linux, Python 3, numpy e le librerie `libEGL` e `libGLESv2` (OpenGL ES 3.1, programmi di calcolo); una testa sulla stessa rete; un portatile con `sshpass`, un browser e una videocamera. Non servono immagini né dati: l'occhio guarda la videocamera, e le forme di prova dei tentativi le disegna la pagina.

Indirizzi e chiavi stanno in variabili d'ambiente, sul portatile:

| Variabile | Cosa contiene |
|---|---|
| `FLEET_HEAD` | indirizzo della testa visto dal portatile |
| `FLEET_PASSWORD` | la parola d'ordine per entrare nella testa |
| `FLEET_BODIES` | indirizzi dei corpi visti dalla testa, separati da virgole |
| `FLEET_HEAD_INSIDE` | indirizzo della testa visto dai corpi |
| `FLEET_PYTHON` | cartella di Python su testa e corpi (dentro: `bin/python3` e `lib`) |
| `FLEET_TOOLS` | cartella, sulla testa, del modulo `entra` |
| `FLEET_KEY` | parola d'intesa fra testa e corpi |

```
python3 -B occhio/avvia.py avvia 3     # accende l'occhio su 3 corpi
python3 -B occhio/serve.py             # ponte: poi il browser su http://127.0.0.1:8765
python3 -B occhio/avvia.py stato
python3 -B occhio/avvia.py ferma
```

Per un tentativo: `python3 -B tentativi/avvia.py avvia 04_occhi 1` e `python3 -B tentativi/serve.py 04_occhi`. Questo ponte scrive i numeri di ogni fotogramma in `<tentativo>/prove/`.

Il modulo `entra` non è in questo repository: è il modo in cui la testa parla ai corpi. `lancio.py` ne usa due funzioni: `ssh(comando, indirizzo)`, che dà un risultato con `.stdout`, e `manda_file(da, a, indirizzo)`. Senza una flotta si possono lanciare a mano `testa.py 1` e `corpo.py <indirizzo> 8899` con la stessa `FLEET_KEY`, e `serve.py` con `FLEET_HEAD`: così non è stato provato.
