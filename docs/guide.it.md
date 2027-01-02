# OpenVpnManager

## Per iniziare

Una VPN fa passare il traffico internet di questo decoder in un tunnel cifrato fino al server che scegli. OpenVpnManager usa le configurazioni OpenVPN (.ovpn o .conf) e WireGuard (.conf), cioè i file forniti dal tuo servizio VPN o dal tuo router.

1. Copia i file in /tmp o su una chiavetta USB: .ovpn con i suoi certificati, .conf di WireGuard, oppure lo zip del fornitore.

2. Apri la scheda Importa (tasto 2, oppure CH+): i file vengono trovati da soli. Segna quelli che vuoi e premi VERDE.

3. Se richiesti, scrivi nome utente e password. Con molti fornitori NON sono quelli del sito: cerca "OpenVPN" o "configurazione manuale" nel tuo account.

4. Scegli la VPN e premi OK. Quando lo scudo è verde sei collegato.

## Schermata principale

A sinistra: le tue VPN. A destra: la connessione, con l'indirizzo visto da internet e il suo paese.

OK / VERDE: collega o scollega la VPN evidenziata. Se ce n'è un'altra attiva, prima viene chiusa.

Le schede in alto: CH+ / CH- oppure i tasti 1 - 4. Le mie VPN, Importa, Test, Impostazioni.

Tasto 0: misura il ping e collega la VPN più veloce, tra le preferite se ne hai almeno due. BLU segna una preferita: resta in cima alla lista, con una stella.

Pausa: BLU sulla VPN collegata. Dopo i minuti che scegli torna da sola.

GIALLO: ping dei server. BLU: altri server, siti, accesso, rinomina ed elimina la VPN evidenziata, log.

EXIT: chiude questa finestra, la VPN resta collegata.

INFO: versione, aggiornamenti e come sostenere il progetto.

Colori dello scudo: verde collegata, giallo in collegamento, rosso errore, grigio spenta.

## Importazione

La ricerca comprende /tmp, USB, hard disk, /media/hdd/vpn e /etc/openvpn. BLU: scegli un'altra cartella.

Dal telefono o dal PC: la prima riga della scheda Importa. Inquadra con il telefono il codice sulla TV, o scrivi l'indirizzo nel browser del PC. Scegli i file, incolla utente e password e invia. La pagina funziona solo nella rete di casa e solo mentre la finestra è aperta sulla TV.

OK segna un file, GIALLO li segna tutti, VERDE importa. Se non ne segni nessuno, VERDE importa quello evidenziato.

A WireGuard basta il file .conf: niente nome utente e password, la chiave è già dentro.

Certificati e chiavi devono stare nella stessa cartella del file .ovpn, o nello stesso zip.

Per importare anche l'accesso, aggiungi un file di testo chiamato login.txt: nome utente nella prima riga, password nella seconda.

Tutto viene copiato dentro il decoder e può leggerlo solo il sistema: poi puoi togliere la chiavetta e cancellare gli originali.

Per sicurezza i comandi dentro le configurazioni vengono tolti: un file preso da internet non può avviare programmi sul decoder.

## Altri server

Un file del provider vale per un solo server. Per averne altri: BLU sulla VPN, poi Scegli un altro server.

Scegli il paese, poi il server: il più veloce è in cima. Si aggiunge una nuova VPN, con lo stesso accesso o la stessa chiave, e la vecchia resta.

Funziona con CyberGhost, Proton, NordVPN, Surfshark, Mullvad e IVPN. Per gli altri scarica un altro file dal sito e importalo.

NordVPN: importa il file WireGuard del tuo account, oppure apri Importa, Dal telefono o dal PC, e incolla un token di accesso: il plugin aggiunge da solo il server più vicino.

Con un account Proton gratuito si vedono solo i server gratuiti: la sua chiave non apre gli altri.

Le liste arrivano dal progetto pubblico gluetun-servers su GitHub e si aggiornano una volta a settimana.

## Siti

Puoi scegliere cosa passa da una VPN: tutto, solo alcuni siti, oppure tutto tranne alcuni siti.

BLU sulla VPN, poi Siti che usano questa VPN. VERDE aggiunge i siti, OK sulla prima riga cambia la scelta.

Elenchi più lunghi: scrivili in un file di testo, un sito per riga, e copialo in /tmp o su USB. GIALLO salva il tuo elenco allo stesso modo, per condividerlo.

Con solo alcuni siti, i canali e tutto il resto tengono la piena velocità della tua linea. Se la VPN cade, quei siti si fermano: non usano mai la linea normale.

BLU controlla da dove passa ogni sito. Uno streaming usa spesso più siti: se un video non parte, ne manca uno nell'elenco.

Le app che non usano il DNS del decoder ignorano l'elenco.

## Trova i siti

Un video su internet usa più siti, e di solito se ne conosce solo una parte. Il plugin li trova per te: per 10 minuti si segna ogni sito chiesto dal decoder.

1. Se il video funziona solo con la VPN, prima collegala, per tutto il traffico.

2. BLU sulla VPN, Siti che usano questa VPN, VERDE, Trovali da un video, Sì.

3. Chiudi il plugin e avvia il video adesso. Se era già aperto, chiudilo e riaprilo: i siti vengono chiesti solo all'inizio. Basta mezzo minuto.

4. Torna nella stessa finestra e premi VERDE. In cima ci sono gli ultimi siti chiesti: OK segna quelli giusti, VERDE li aggiunge.

Quali segnare? Il nome del servizio e quelli con parole come video, cdn, live o stream. Esempio, un video di YouTube: youtube.com, googlevideo.com e ytimg.com.

Quali no? Picon, EPG, meteo, aggiornamenti del decoder: sono stati solo chiesti negli stessi minuti.

5. Esci dalla finestra: la VPN si ricollega con il nuovo elenco. Prova il video. Se non parte manca un sito: ripeti la ricerca.

6. Quando funziona, GIALLO salva l'elenco in un file di testo: condividilo, così gli altri non devono cercare.

Non funziona con i canali satellitari e con i film sul disco: non usano internet.

## Canali

Un canale internet può accendere una VPN da solo: apri il canale, poi BLU sulla VPN, Canali che accendono questa VPN, e VERDE.

Puoi scegliere solo quel canale o tutti quelli dello stesso server. Quando lasci il canale la VPN si spegne, oppure torna quella che avevi prima.

Va bene anche un bouquet intero: valgono anche i canali che aggiungi dopo.

Il contrario: BLU, Canali senza VPN. Mentre guardi uno di questi canali la VPN è spenta, per tutto il decoder, poi torna.

## Impostazioni

Collega all'avvio: quando il decoder si accende, l'ultima VPN usata si collega da sola.

Server DNS: "Dalla VPN" è la scelta più sicura. "Personalizzati" usa i due indirizzi che scrivi. "Non cambiare" tiene quelli della tua rete, e il tuo operatore può vedere quali siti apri.

Mostra indirizzo pubblico: chiede a ipinfo.io (o ip-api.com) quale indirizzo vede internet. Disattivalo se non vuoi questa richiesta.

Le modifiche ai DNS valgono dalla prossima connessione.

Riavvia lo streaming: quando la VPN si collega o si scollega, il canale internet che stai guardando riparte da solo con il nuovo indirizzo.

Ferma internet se cade la VPN: niente esce sulla linea normale finché la VPN non torna. La rete di casa continua a funzionare. Per riaprire internet: BLU, prima riga, oppure scollega la VPN.

VPN a orario: La VPN si accende e si spegne da sola a questi orari. SINISTRA / DESTRA: 15 minuti, OK: elenco delle ore. Se la spegni a mano resta spenta fino alla volta dopo; se era già accesa, alla fine resta accesa.

Spegni la VPN in standby: si spegne quando il decoder va in standby e torna quando lo riaccendi. Durante le registrazioni resta accesa, ed è pronta un minuto prima di un timer. In standby il decoder usa la linea normale.

Avvisi sullo schermo: mentre guardi la TV ti avvisa se la VPN cade e quando torna.

Log di debug: scrive tutto quello che fanno il plugin e OpenVPN. Attivalo solo per cercare un problema. Nomi utente e password non vengono mai scritti.

Cartella dei log: dove si salvano log e rapporti. Se il disco non c'è, si usa /tmp.

## Copia di sicurezza

Impostazioni, Salva tutto su USB: VPN, accessi, siti, canali e impostazioni finiscono in un solo file. Dopo una nuova immagine installa il plugin e scegli Rimetti una copia.

Il file contiene le tue password e le tue chiavi: tienilo per te e non pubblicarlo mai.

## Test e dettagli

Test di velocità: VERDE misura download, upload e ping. BLU confronta la linea senza VPN e con la VPN, poi rimette tutto com'era.

Dettagli della connessione: indirizzo pubblico e locale, tunnel, cifratura, certificati, DNS e traffico, aggiornati ogni 2 secondi.

Test privacy: controlla l'indirizzo visto dai siti, il percorso del traffico, i server DNS e IPv6. La prima volta fallo una volta senza VPN: così il plugin impara a riconoscere il tuo operatore.

Ping: quando possibile si misura con un vero pacchetto OpenVPN. Se il numero manca, il server non risponde ai test, ma può funzionare lo stesso.

## Accesso da fuori

Un'altra VPN, usata solo per entrare in questo decoder da fuori, resta accesa insieme a quella del plugin. Se prende tutto il traffico le due non possono stare insieme. Fai la prima prova da casa.

Funziona con OpenVPN e con WireGuard, in ogni modo dei siti. Il server dell'altra VPN si raggiunge sempre sulla linea normale: può partire dopo, riavviarsi, o restare acceso quando la VPN del plugin è caduta e internet è fermo.

Se l'altra VPN prende tutto il traffico, il plugin chiede cosa fare. La prima scelta è per chi entra da fuori: restano accese tutte e due, l'altra porta solo la sua rete e internet passa dalla VPN del plugin.

Se questo decoder è lui stesso un server VPN, le risposte a chi è fuori possono perdersi nella VPN del plugin: chiede conferma, una volta sola. Con "Solo questi siti" non c'è problema.

Per provarlo usa il telefono con i dati mobili, non con il Wi-Fi di casa.

## Problemi

Accesso rifiutato: controlla nome utente e password (BLU), maiuscole comprese, e che l'abbonamento sia attivo.

Server non raggiungibile: prova un altro server, o una configurazione TCP al posto di UDP.

WireGuard non risponde: la chiave può essere scaduta o il server cambiato. Scarica un file nuovo dal tuo fornitore. Alcune reti lo bloccano: prova OpenVPN con TCP.

Nome del server non trovato: il decoder non ha internet o il suo DNS non risponde. Scollega e controlla la rete.

Certificato non valido: controlla data e ora del decoder, poi scarica di nuovo i file dal fornitore.

IPv6: con WireGuard passa nella VPN quando la configurazione ha un indirizzo IPv6 e tutto il traffico usa la VPN. Un server con solo un indirizzo IPv6 richiede IPv6 anche sulla tua linea.

IPv6 nella VPN: solo per WireGuard. Con "No" la VPN usa IPv6 solo se la tua linea lo ha, così niente esce senza protezione. Scegli "Sì" per averlo anche quando la tua linea non lo ha. Vale dal prossimo collegamento.

Collegato ma lento: scegli un server più vicino. La cifratura è pesante per i decoder più vecchi.

Canali o card non funzionano con la VPN attiva: il fornitore del servizio può bloccare gli indirizzi VPN. Scollega e riprova.

Test > Log e rapporto: BLU prepara un file senza indirizzi e nomi, per chiedere aiuto sul forum.
