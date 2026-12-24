# Risultati completi

Tutti i numeri, tentativo per tentativo, presi dalle note di lavoro del 21, 22 e 23 dicembre 2026. Il riassunto e le figure stanno nel [README](README.md).

Come leggere:

- **Errore**: differenza media fra immagine rifatta e immagine vista, in livelli di grigio su 255.
- **Somiglianza**: quanto si somigliano i codici di due immagini, in %. Da `02_neuroni` a `04_occhi` è la parte di neuroni in comune fra due codici (intersezione diviso unione). In `05_classico` è il coseno fra le forze dei vincitori.
- **Forme di prova**: una griglia di 3 forme (triangolo, quadrato, cerchio) × 4 posti × 2 misure = 24 configurazioni, bianche su nero, disegnate dalla pagina. L'occhio non riceve mai il nome della forma: serve solo alla testa per misurare.
- **Giudizio a occhio**: qui il verdetto si dà guardando l'immagine rifatta. Dove le note riportano un giudizio a occhio, è scritto così.
- I corpi hanno una lettera al posto del nome. Per il corpo C le note scrivono Core i7-6700T con grafica HD 530, per il corpo A la stessa grafica; B, D ed E sono dello stesso gruppo di mini PC.
- «Sul Mac» vuol dire: rete provata in piccolo sul portatile, con numpy. «Sul corpo» o «dal vivo»: sulla flotta, con i fotogrammi mandati dalla pagina.

Quasi ogni numero è una corsa sola.

## 1. `01_forme` — catalogo di forme (21 dicembre, chiuso)

Prove dal vivo su 13 corpi.

Com'era fatto: il fotogramma 320 × 240 tagliato in 1.200 quadretti 8 × 8, distribuiti ai corpi. Un quadretto sono 64 valori a 4 bit. Ogni corpo tiene un catalogo di forme imparate (media che si aggiorna); un quadretto è «già visto» se la distanza massima da una forma sta entro il rumore di quel posto. Si disegna sempre la forma più vicina. Legami nel tempo (forma che segue forma nello stesso posto) e nello spazio (forme dei 4 vicini). Distanze calcolate sulla grafica integrata.

Esiti, in ordine:

| Prova | Esito |
|---|---|
| Distanza media sui 64 pixel | cieca, macchie: pupille e occhiali spariscono nella media |
| Distanza massima | più veloce, ma una faccia risulta sempre «nuova» anche da ferma |
| Rumore come mediana unica dell'immagine | decisa dallo sfondo buio; ai cambi di luce la soglia si allargava |
| Rumore per posto + forma più vicina | errore 5,6 su 255 (prima 14,2). Giudizio a occhio: ogni quadretto sceglie per conto suo, l'immagine non è coerente |
| Distanze sulla grafica | molto più veloce (nessun numero scritto) |
| Forma cercata anche spostata, 81 posizioni | calcolo 80 volte più pesante. Giudizio a occhio: molto peggio. Il minimo su 81 posizioni passa la soglia per caso |
| Quadretti sovrapposti di mezzo lato (4.661) | i cubotti spariscono, ma l'immagine è sfocata, come senza occhiali |
| Ogni pixel dalla forma più sicura fra le 4 | fluidità molto ridotta. Corpo al 12% di CPU, testa all'1%: i corpi aspettano la scheda, che rimanda decine di MB a fotogramma |

I sei tempi di un fotogramma (fotogramma 1.196, 4,3 fotogrammi al secondo = 233 ms, circa 21.000 forme per corpo), in ms, tipici dei 13 corpi:

| Tempo | ms |
|---|---|
| carica quadretti e forme sulla scheda | 2–6 |
| calcolo delle distanze sulla scheda | 46–65 |
| ritorno della tabella al processore | 3–32 (circa 30 sui Core i7-6700T, 3–14 sugli i7-47xxT) |
| scelta con i legami (ciclo Python) | 33–78 |
| aggiornamento di forme e legami | 2–4 |
| attesa del fotogramma dopo | 47–113, tipico 95 |

Il corpo lavora circa 140 ms su 233: il 40% del tempo è attesa. Con scheda e scelta fatte insieme (quadretti in 4 pezzi) da fermo occhi, bocca e dettagli appaiono quasi subito; in movimento resta una macchia.

Perché è chiuso: una forma è una media di pezzi, mai più nitida di essi; 16 grigi a gradini; forme in crescita senza fine (circa 6.000 per corpo dopo 360 fotogrammi). È un dizionario di pezzetti, simile alla quantizzazione vettoriale classica. Catalogo, soglia, punteggio dei legami e scelta della forma sono regole scritte a mano: in mezzo non c'è niente che emerga.

## 2. `02_neuroni` — neuroni che guardano tutta l'immagine (22 dicembre, sospeso)

Quattro pezzi: ogni neurone ha un disegno; pochi accesi (si accende chi toglie più differenza, finché la differenza resta sopra il rumore misurato dal vivo); immagine rifatta = somma dei disegni degli accesi; si impara dalla differenza fra vista e rifatta.

| Prova (un corpo) | Numeri | Lettura |
|---|---|---|
| 1.024 neuroni fissi, differenza divisa in parti uguali | 1,9 fotogrammi al secondo, errore 7,5, 437 accesi | i neuroni sono foto della stanza simili fra loro: stampo fisso |
| Ognuno impara la sua parte | CPU piena, 1–2 secondi a fotogramma | i neuroni più usati diventano pezzi (archi del contorno, bordi degli occhiali) |
| Forme ferme, identiche al pixel | stessa forma 100%, forme diverse 42%; accesi 236, 346, 387 | troppo buono: memoria di tre foto |
| Forme in posto e misura a caso | stessa forma 1–27%, forme diverse 2–29%; 1.024 usati su 1.024 dal fotogramma 97 | non riconosce: ogni neurone guarda pixel fissi |
| Neuroni che nascono (4.352 fotogrammi in 7,5 minuti) | 532 nati, 0,115 a fotogramma; stessa forma 0–17%, diverse 0–8% | album di foto: un neurone per comparsa, crescita senza fine |
| Griglia a 24 configurazioni, prima corsa (598 fotogrammi) | 23 neuroni; configurazione 84–100%, stessa forma altrove 4–7%, altra forma stesso posto 38–57% | rappresentazioni miste: meno neuroni che configurazioni |
| Griglia, seconda corsa (3.863 fotogrammi in 5 minuti) | 24–27 neuroni; errore 0,34 (massimo 1,8); configurazione 100%, stessa forma altrove 6–12%, altra forma stesso posto 40–58% | riconosce le configurazioni. Il posto emerge da solo, l'identità no |
| Neurone = piccolo disegno provato in ogni posto (convoluzione via FFT) | 11 neuroni; stessa forma altrove 45–53%, altra forma stesso posto 37–53% | l'identità sale, ma il distacco è circa +5 e instabile |
| Lo stesso, provato a ogni misura | preparare 239 misure: 0,93 s con 1 filo, 0,27 s con 4; poi errore 20 e meno di 1 fotogramma al secondo | un neurone spiegava tutto: identità 100% senza significato. Tolto |
| Videocamera, 856 fotogrammi | 2 neuroni; 855 fotogrammi col solo primo neurone | il primo neurone nasce come foto intera e si riscrive: copia diretta |
| Rimedio «media» (ogni neurone corregge di 1 su le sue accensioni) | videocamera, 1.202 fotogrammi: errore 35. Forme, 17 minuti: errore da 0,5 a 7,9, sotto 2 fotogrammi al secondo | i neuroni non seguono più la scena. Giudizio a occhio: non va |

Qui la grafica non serviva: le FFT sono limitate dalla memoria, e la grafica integrata usa la stessa memoria.

## 3. `03_reticolo` — un neurone per pixel (22 dicembre)

Un neurone per pixel, con uno stato. Ogni pixel rifatto nasce dai neuroni dei suoi 8 vicini, mai dal proprio (altrimenti basterebbe copiare). Per ogni pixel, fra tutti i valori entro il rumore dal pixel vero si cerca quello che sposta meno ciò che la rete ha generato: è un duale di Lagrange risolto in forma chiusa, e il moltiplicatore è il «prezzo» del pixel. L'entropia media dei neuroni è tenuta al punto medio, per dare un riferimento. Cinque programmi di calcolo sulla grafica integrata.

Cose note a cui somiglia: reti neurali cellulari, Hopfield e Boltzmann a vicini, il «punto cieco» (il pixel escluso dal proprio ingresso), massima entropia con vincoli.

Tentativi falliti prima della versione che gira (Mac, 64 × 48):

| Variante | Numero |
|---|---|
| Prezzo accumulato + àncora di entropia sugli stati | errore 2,4 dopo 80 fotogrammi, ma legami che crescono senza fine (0,37 → 1,8 e oltre) |
| Legami chiusi fra −1 e 1 | stabile, errore fermo a 18–26; sulle forme prezzo a 244, stati a 113 |
| Legami come ripartizione positiva sugli 8 vicini | errore 9 sulla scena ferma; sulle forme 2.000 passi a fotogramma senza fermarsi, prezzo a 400 |
| Àncora quadratica sui legami | stabile, errore 14–25 |
| Prezzo con passo proporzionato alla risposta della rete | prezzo al tetto (131.071), stati a 155.786; a ogni cambio di scena i legami muoiono a zero |

Causa comune: un prezzo che si accumula su un vincolo che la rete non riesce a soddisfare cresce senza limite, e ogni àncora abbastanza forte da fermarlo rovina la precisione.

Versione che gira, Mac, 64 × 48, ultimi 20 fotogrammi di 60:

| Scena | Errore | Passi a fotogramma |
|---|---|---|
| ferma | 0,41 | 2 |
| cerchio che scorre | 3,95 | 26 |
| rumore (scarto 3) | 5,1 | 26 |
| forme bianco e nero | 6,5 | 36 |
| scene che si alternano ogni 25 fotogrammi | 44 | non scritto |

Sul corpo A, grafica contro numpy a 64 × 48: stessi passi, differenza media 0,001 livelli. A 320 × 240 sulla grafica: 2,1–2,3 ms a passo, circa 9–14 fotogrammi al secondo.

Dal vivo sul corpo, forme di prova:

| Corsa | Fotogrammi al secondo | Errore | Stessa configurazione | Stessa forma altrove | Altra forma stesso posto |
|---|---|---|---|---|---|
| prima (617 fotogrammi) | 6 | 3,7–4,8 | 54–77% | 4–29% | 48–52% |
| seconda, rumore corretto (514 fotogrammi) | 6,9 | 0,34–0,48 | 82–98% | 0–6% | non scritto |

La correzione fra le due corse: il rumore non è più la media del cambiamento fra fotogrammi, ma la mediana del cambiamento sull'immagine diviso 0,6745 per la radice di 2 ln N. Con la media, dove qualcosa si muove la soglia si allarga e la rete smette di guardare proprio lì.

Esito: non diverge e ricostruisce entro il rumore, ma ogni neurone e ogni legame appartiene a un posto.

## 4. `04_occhi` — tipi di neurone che valgono ovunque (22 dicembre)

Lo stato del neurone è il pixel vero. Ogni pixel viene rifatto dagli 8 pixel vicini con 8 legami, e i legami appartengono a un tipo di neurone, uguale in tutta l'immagine. Per ogni pixel la grafica prova tutti i tipi e sceglie il migliore. I tipi partono da 1 e nascono dal pixel peggio spiegato. Il codice è l'insieme dei tipi usati nel fotogramma, senza il «dove».

Cose note a cui somiglia: previsione lineare locale a più modelli, dizionario convoluzionale, «sacco di tratti locali». La forma di un tipo emerge; l'indipendenza dal posto viene dalla struttura.

Mac, 80 × 60, forme che scivolano e sfumano, 8.000 fotogrammi:

| Prova | Tipi nati | Stessa configurazione | Stessa forma (altro posto o misura) | Altra forma |
|---|---|---|---|---|
| seme 1, 2 pixel a fotogramma | 110 | 99% | 93% | 68% |
| seme 7, 1 pixel a fotogramma | 144 | 99% | 94% | 84% |
| seme 3, rumore da videocamera (scarto 2,5) | 61 | 83% | 83% | 77% |

Errore 0,1–0,2 su 255 (2,5 col rumore, cioè il rumore stesso). Posto e misura non spostano niente: differenze sotto 1 punto.

Corpo A, 320 × 240, dal vivo (2.925 fotogrammi, 4 minuti): 12 fotogrammi al secondo (il limite è la rete di casa: il corpo ci mette 25 ms), errore 0,01, 76 tipi, stessa configurazione 98%, stessa forma 76–80%, altra forma 57–60%.

Provato sul Mac per leggere meglio il codice:

| Prova | Numero | Esito |
|---|---|---|
| Pesare ogni tipo per l'informazione che porta | 62% contro 15% (seme 1), 41% contro 24% (seme 7), 46% contro 27% (rumore) | il distacco passa da 1,1–1,4 volte a 1,7–4 volte. È un modo di misurare, non messo nel codice |
| Matrice di chi si accende con chi (PPMI), codice = somma delle righe | 97% contro 88%; col rumore 96% contro 94% | peggiora: spalma tutto sui tipi comuni. Scartata |
| Tipi con lo stato libero, come in 03 | errore 0,3; nascono 300–400 tipi | ogni tipo spiega qualunque cosa: identità uguale al «dove» |

Limiti: un tipo vede solo 8 vicini, quindi distingue le forme dai bordi e dagli angoli, non dall'insieme. L'immagine rifatta nasce dai pixel vicini veri: non è generata da un codice più piccolo. Il numero dei tipi sale sempre. Mai provato con la videocamera.

## 5. `05_classico` — la rete classica (22–23 dicembre, tenuta)

Autoencoder convoluzionale a vincitore unico (Makhzani e Frey, 2015, *Winner-Take-All Autoencoders*), retropropagazione e Adam. Scritto a mano in numpy perché sui corpi non c'è torch.

Numeri scelti a mano: riduzione 4, 32 mappe, pezzo 25, zona 10 (all'inizio 20), lotto 8, 256 ricordi, passo 0,001. Il codice è piccolo: 1.152 numeri per 76.800 pixel.

Controllo: pendenze della rete in numpy contro torch sul Mac, uguali fino a 1e-8, stessi vincitori, stessa immagine.

### 5.1 Forme e immagini naturali

Mac, 80 × 60, forme di prova. Somiglianza del «cosa» e distanza del «dove» in pixel (i posti distano 40–50):

| Prova | Stessa forma, altro posto | Stessa forma, altra misura | Altra forma | Dove: stesso posto | Dove: altro posto |
|---|---|---|---|---|---|
| 12.000 fotogrammi, seme 1 | 97% | 88% | 50–52% | 3 | 40 |
| 6.000, seme 7, 1 pixel a fotogramma | 98% | 91% | 53–56% | 2–3 | 39 |
| 6.000, seme 3, rumore da videocamera (scarto 2,5) | 97% | 88% | 54–57% | 3 | 40 |

Errore a forma ferma nei quattro quarti della corsa lunga: 2,7 → 2,0 → 1,7 → 1,5. Il rumore non stringe il margine.

Immagine naturale (miniature che scorrono, 5.000 fotogrammi): errore 10–12 dove un grigio solo farebbe 20–36, riconoscibile ma sfocata. Con zone da 10 pixel: errore 6–7, molto più nitida, ma il passo sul corpo costa 2,5 volte (210–270 ms).

Corpo A dal vivo, 320 × 240, forme, 7 minuti (7.845 fotogrammi, 4.220 passi di studio): 17–19 fotogrammi al secondo, 12 passi di studio al secondo, un passo 100 ms. Stessa configurazione 96–99%, stessa forma altrove 88–94%, altra forma stesso posto da 89% a 68% (ancora in discesa). Dove: stesso posto 7–10 pixel, altro posto 155–160 pixel. Errore 2,3–4,2. Nessuna deriva. I numeri del Mac sono a 12.000 passi, cioè circa 17 minuti di vita sul corpo.

### 5.2 Il disturbo

La rete riceve l'immagine sporcata con rumore e deve rifare quella pulita: è un autoencoder che toglie il rumore (Vincent, 2008). Il disturbo parte dal massimo (tutta la scala dei grigi) e poi vale quanto l'errore dell'ultimo passo di studio. Anche il fotogramma dal vivo è visto col disturbo.

| Prova | Con disturbo | Senza |
|---|---|---|
| Mac, forme, 6.000 fotogrammi: stessa forma altrove | 97% | 98% |
| altra misura | 85% | 88% |
| altra forma | 58–62% | 54–57% |
| errore | 2,1 | 1,9 |
| Mac, immagine naturale: errore | 11,6 | 11,3 |

Sul Mac il disturbo scende da 255 a 11 livelli (forme) e da 255 a 15 (immagine naturale). Sul corpo, videocamera, primi 3 minuti e mezzo (2.400 fotogrammi): disturbo 9,7 → 4,7 livelli, errore 7,3 → 4,3, errore sui ricordi 6,8 → 3,1.

Mappe che non si accendono: sulla videocamera 14 su 32 (senza disturbo erano 4); sul Mac 1 su 32. Causa non trovata. Non restano spente per sempre: a un cambio di scena sono passate da 14 a 6 in due minuti.

Zone da 20 a 10 pixel, videocamera, a 100 secondi dalla nascita: errore 2,9–3,1 (con zone da 20 era 4,3–5). Costo: 11 fotogrammi al secondo invece di 17, 5,6 passi di studio al secondo invece di 12.

### 5.3 Due corpi con l'errore in comune

Ogni corpo vede tutto il fotogramma e ha le sue 32 mappe. La testa somma le immagini. Ogni corpo studia su: immagine vera meno ciò che hanno generato gli altri. Sul cavo 38 KB a corpo a fotogramma. Videocamera, zone da 10, a parità di secondi di vita (le scene non sono identiche):

| Vita | Un corpo (A) | Due corpi (A + B) |
|---|---|---|
| 60–100 s | 3,16 | 3,28 |
| 100–150 s | 2,86 | 3,30 |
| 150–200 s | 2,67 | 2,97 |
| 200–260 s | 2,56 | 2,80 |

A 4 minuti: nessun guadagno, 8,5 fotogrammi al secondo invece di 10,6. Ma era letto troppo presto. Giudizio a occhio durante la corsa: la definizione sale piano, si cominciano a vedere gli occhi. Stessa corsa, a finestre di 2 minuti:

| Vita | Errore | Disturbo | Mappe accese (primo + secondo corpo) |
|---|---|---|---|
| 0–2 min | 4,66 | 8,5 | 9 + 9 |
| 2–4 min | 2,94 | 4,4 | 7 + 9 |
| 4–6 min | 2,78 | 3,9 | 9 + 10 |
| 6–8 min | 2,03 | 3,5 | 11 + 10 |
| 8–10 min | 1,47 | 2,6 | 13 + 10 |
| 10–12 min | 1,31 | 2,2 | 13 + 12 |
| 14–16 min | 1,31 | 2,0 | 12 + 12 |

Il corpo solo, fra 7 e 12 minuti, stava a 1,82 con 16 mappe accese. Dopo 10 minuti i due corpi usano 25 mappe contro 16 e l'errore è più basso (scene diverse, un confronto solo).

### 5.4 Disturbo = parte rumorosa dell'errore

Il disturbo non vale più tutto l'errore (radice della media dei quadrati) ma la mediana dell'errore assoluto diviso 0,6745. Due corpi, videocamera, contro la corsa di prima (scene diverse):

| Vita | Errore prima | Errore dopo | Disturbo prima | Disturbo dopo | Mappe accese prima | Dopo |
|---|---|---|---|---|---|---|
| 0–2 min | 4,66 | 3,91 | 8,5 | 4,5 | 9 + 9 | 12 + 12 |
| 2–4 min | 2,94 | 3,04 | 4,4 | 2,2 | 7 + 9 | 14 + 9 |
| 4–6 min | 2,78 | 2,10 | 3,9 | 1,6 | 9 + 10 | 17 + 10 |
| 6–8 min | 2,03 | 2,04 | 3,5 | 1,5 | 11 + 10 | 18 + 10 |
| 8–10 min | 1,47 | 2,04 | 2,6 | 1,5 | 13 + 10 | 19 + 9 |

Esito misto: parte più in fretta e accende più mappe (28 contro 23), ma dai 4 minuti l'errore resta fermo a 2,0. Un confronto solo non decide. È la forma rimasta nel codice.

### 5.5 Sonda: copia o comprensione?

Due corpi vivi da 20 minuti sulla videocamera (9.600 fotogrammi, 11.400 passi). Immagini mai viste. Errori a 80 × 60, su 255:

| Immagine mai vista | Un grigio solo | Rifatta | Sporcata con rumore 25: entra | Esce |
|---|---|---|---|---|
| quadrato | 57,8 | 13,7 | 10,2 | 20,0 |
| cerchio | 42,6 | 5,8 | 10,3 | 11,6 |
| triangolo | 46,0 | 9,0 | 10,1 | 14,0 |
| costa (naturale) | 28,6 | 35,9 | 20,1 | 27,9 |
| monti (naturale) | 27,4 | 25,4 | 18,6 | 27,4 |
| solo rumore | 63,3 | 59,6 | non scritto | non scritto |

Sulla sua scena, negli stessi minuti: 1,2–2,0.

- Non copia: il solo rumore non lo sa rifare (59,6, come un grigio). Una copiatrice starebbe vicino a 0.
- Ha imparato la stanza, non il vedere: sulle immagini naturali mai viste va come un grigio solo o peggio. Sulle forme qualcosa di generale c'è.
- Non toglie il rumore forte: l'immagine sporcata esce peggio di come entra. Il disturbo con cui studiava era sceso a 1,3–1,5 livelli.

### 5.6 Zone coperte durante lo studio (tolte)

A ogni passo di studio una parte delle zone 10 × 10 di ogni immagine è coperta col suo grigio medio (frazione a caso fra 0 e 1). Sonda a 20 minuti, stesse immagini, prima → dopo:

| Immagine | Rifatta da pulita | Uscita da sporca (rumore 25) | Dentro le zone coperte a scacchi: senza far niente → rete |
|---|---|---|---|
| quadrato | 13,7 → 38,0 | 20,0 → 38,8 | 57,9 → 51,2 |
| cerchio | 5,8 → 24,3 | 11,6 → 29,3 | 42,7 → 34,2 |
| triangolo | 9,0 → 22,8 | 14,0 → 27,5 | 46,0 → 29,9 |
| costa | 35,9 → 55,8 | 27,9 → 54,4 | 28,7 → 47,3 |
| monti | 25,4 → 41,0 | 27,4 → 39,9 | 27,4 → 39,8 |

Sulla sua scena: errore dal vivo 5,4 (prima 1,3–2,0), disturbo salito a 15–16 livelli (prima 1,5). Peggio su tutto. Due cause non separate: il disturbo era misurato anche dentro le zone coperte, e la frazione coperta andava da 0 a 100%. Limite di struttura: ogni neurone vede 9 × 9 pixel e disegna un pezzo 25 × 25, quindi una zona coperta si riempie solo dai vicini entro 12 pixel.

### 5.7 La grafica integrata nello studio

Corpo C (Core i7-6700T, HD 530), lotto 8, 80 × 60, 32 mappe, zone da 10. Secondo strato della rete più vincitori per zona:

| Dove | Tempo |
|---|---|
| processore (numpy) | 49,1 ms |
| grafica, tutto compreso | 18,6 ms |

Stessi risultati: differenza massima 1,3e-6, posti dei vincitori uguali al 100%. Stesse pendenze del processore (differenza 2e-9).

Passo di studio intero nel caso peggiore (rumore pieno, tutti i vincitori vivi): 275 ms sul processore, 228 ms con la grafica. Lì pesa la parte sparsa dei vincitori, che resta al processore. Dal vivo su 2 corpi, videocamera: passi di studio al secondo da 11,8 e 10,9 a 16,1 e 13,6; fotogrammi al secondo da 7,6 a 9,6. Il fotogramma dal vivo resta sul processore. Sui corpi con la HD 4600 non è stata provata.

### 5.8 Scambio delle scoperte fra corpi (tolto)

Ogni corpo ha la sua rete intera ed esplora per conto suo; la testa mostra il corpo che sbaglia meno. A fine giro (33 passi di studio) ogni corpo offre una mappa che toglie errore; chi riceve la mette al posto della sua peggiore e la tiene solo se fa meglio. Cose note a cui somiglia: modello a isole, popolazioni di modelli, distillazione.

Controlli sul corpo C: fra due reti nate diverse chi adotta rifà la risposta dell'altro al 98%; adozione in 178 ms; il conto del punteggio allunga il passo di studio da 228 a circa 300 ms.

| Lancio (corpo C da solo; A, B, D insieme) | Esito |
|---|---|
| primo | un corpo esploso in 5 secondi: disturbo a 1e13. A memoria quasi vuota il giro durava 1 passo: 4–7 adozioni per corpo in 50 fotogrammi, imitazione anche a −76% |
| secondo, giro sempre di 33 passi | il trio esplode alla prima adozione (passo 66–70): imitazione a −614% e −124%, disturbo a 1e13, due corpi caduti |
| causa, trovata sul corpo E | su immagini lisce i minimi quadrati danno pesi enormi: 448 contro 0,1 normali, imitazione −28%, errore 743 |
| rimedio: chi adotta guarda le immagini dell'altro col proprio disturbo | imitazione 99%, pesi 0,1, errore dopo l'adozione 13,6 contro 13,3 |
| terzo, a 7 minuti e mezzo (media dell'ultimo minuto) | da solo 2,74; nel trio 2,72 / 2,70 / 2,71. Per corpo 27–37 scoperte adottate e 47–67 respinte; mappe accese 29–31 contro 21 |

Nessun guadagno sull'errore. Così si vede solo il corpo migliore e gli altri non collaborano: serve differenziazione.

### 5.9 Fette uguali

La testa taglia il fotogramma in fette verticali (3 corpi: 120 + 80 + 120 pixel), ogni corpo riceve e rifà solo la sua. Cosa nota: divisione del dominio. Corpo C da solo con l'immagine intera; trio A (sinistra), D (centro), B (destra). Stessi fotogrammi, stesso momento. Medie dell'ultimo minuto:

| Vita | Da solo | Passi/s | Trio | Fette (sinistra / centro / destra) | Passi/s per fetta |
|---|---|---|---|---|---|
| 10 minuti | 5,86 | 5,3 | 5,22 | 4,90 / 6,38 / 4,77 | 32 / 50 / 35 |
| 20 minuti | 5,40 | 5,4 | 5,08 | 4,76 / 6,20 / 4,65 | 37 / 63 / 40 |

Passi di studio in tutto a 20 minuti: 7.038 da solo, 143.303 nel trio. Giudizio a occhio: si vedono le giunture fra le fette; la definizione è ferma. Venti volte lo studio dà 0,3 di errore in meno.

Fette a risoluzione doppia (160 × 120): 5,7 fotogrammi al secondo; le fette larghe studiano a 2,9–3,9 passi al secondo, la centrale a 12. Letta solo a 2,9 minuti (errore 6,70). Prova non conclusa.

### 5.10 Concentrazione

Albero a quattro rami (quadtree) guidato dall'entropia classica dell'istogramma dei grigi. Scartata prima di scriverla l'idea di un corpo per lo sfondo più finestre sui particolari.

| Corsa (videocamera, 3 corpi) | Numeri |
|---|---|
| Partenza da 4 quadranti, 4 matrici per corpo (10 matrici) | su 845 fotogrammi la stessa forma dell'albero (3 grosse, 3 medie, 4 fini) 812 volte. Giudizio a occhio: regioni fisse |
| Partenza dall'immagine intera, 8 matrici per corpo (22 matrici, 7 tagli), primo minuto | 3 forme diverse dell'albero (da 8 a 16 matrici fini), forma cambiata in 41 fotogrammi su 312, circa 5,5 fotogrammi al secondo. Giudizio a occhio: molto meglio, le regioni si muovono |
| La stessa, a 10 minuti (media dell'ultimo minuto) | 5,8 fotogrammi al secondo; errore sull'immagine intera 4,58; per corpo 4,93 / 4,58 / 4,52; matrici in media 1,3 grosse, 7,3 medie, 13,3 fini; 32–41 passi di studio al secondo per corpo; mappe accese 25–29 su 32; forma dell'albero cambiata 3 volte su 347 fotogrammi |

Il confronto con le fette a 10 minuti (5,22) è su un'altra scena: non vale come misura. Giudizio a occhio alla fine: la definizione è aumentata e le matrici fini vanno dove serve.

### 5.11 Chiusura

Giudizio a occhio alla chiusura: il video è dato per buono, il sistema pare capace di vedere, per ora. Il codice che funziona è stato messo in una cartella a parte (qui `occhio/`): tolte le forme di prova e le loro misure, la rinascita al cambio di sorgente, il registro dei fotogrammi. Verifica sulla flotta, 3 corpi: pagina servita, tre fotogrammi di prova, risposta di 213.600 byte come atteso, 22 matrici (2 grosse, 4 medie, 16 fini), nessun errore. La pagina con la videocamera vera, lanciata da quella cartella, si può confermare solo guardandola dal browser: le note non ne riportano l'esito.

### 5.12 Tentativi falliti dentro `05_classico`

| Tentativo | Numero | Causa |
|---|---|---|
| Un vincitore per mappa in tutta l'immagine | sulle forme 97% contro 52%; sul mondo vero errore 15–27 dove un grigio solo fa 35 | troppo pochi pezzi: per questo le zone |
| Ricordi solo fra i più recenti | errore 3,1 → 4,8 | dimentica le forme non viste da poco |
| Tre fili di studio sullo stesso corpo | 14 passi al secondo invece di 12; errore 20, mappe accese da 20 a 3 | i fili si sovrascrivono i pesi |
| Copia a finestre del secondo strato fatta tutta insieme | 76 ms su 115 a passo; a blocchi di 80 numeri il passo scende a 63 ms | memoria attraversata male |
| Autoencoder semplice senza vincitori | errore 0,3; stessa forma 17–27%, altra forma da −10% a 2% | ricostruisce, ma il codice è uguale per tutto |
| Lentezza e contrasto nel tempo sul codice | stessa forma 28–33% contro 17–20%; errore 26 | la ricostruzione crolla |
