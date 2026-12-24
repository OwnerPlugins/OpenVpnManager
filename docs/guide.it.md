# OpenVpnManager

## Per iniziare

Una VPN fa passare il traffico internet di questo decoder in un tunnel cifrato fino al server che scegli. OpenVpnManager usa le configurazioni OpenVPN, cioè i file .ovpn o .conf forniti dal tuo servizio VPN o dal tuo router.

1. Copia i file in /tmp o su una chiavetta USB: il file .ovpn con i suoi certificati, oppure lo zip del fornitore.

2. Premi GIALLO (Importa): i file vengono trovati da soli. Segna quelli che vuoi e premi VERDE.

3. Se richiesti, scrivi nome utente e password. Con molti fornitori NON sono quelli del sito: cerca "OpenVPN" o "configurazione manuale" nel tuo account.

4. Scegli la VPN e premi OK. Quando lo scudo è verde sei collegato.

## Schermata principale

A sinistra: le tue VPN. A destra: la connessione, con l'indirizzo visto da internet e il suo paese.

OK / VERDE: collega o scollega la VPN evidenziata. Se ce n'è un'altra attiva, prima viene chiusa.

GIALLO: importa nuove configurazioni.

BLU: impostazioni.

MENU: accesso, rinomina, elimina, log della connessione, guida, informazioni.

EXIT: chiude questa finestra, la VPN resta collegata.

INFO: versione, aggiornamenti e come sostenere il progetto.

Colori dello scudo: verde collegata, giallo in collegamento, rosso errore, grigio spenta.

## Importazione

La ricerca comprende /tmp, USB, hard disk, /media/hdd/vpn e /etc/openvpn. BLU: scegli un'altra cartella.

OK segna un file, GIALLO li segna tutti, VERDE importa. Se non ne segni nessuno, VERDE importa quello evidenziato.

Certificati e chiavi devono stare nella stessa cartella del file .ovpn, o nello stesso zip.

Per importare anche l'accesso, aggiungi un file di testo chiamato pass.file: nome utente nella prima riga, password nella seconda.

Tutto viene copiato dentro il decoder e può leggerlo solo il sistema: poi puoi togliere la chiavetta e cancellare gli originali.

Per sicurezza i comandi dentro le configurazioni vengono tolti: un file preso da internet non può avviare programmi sul decoder.

## Impostazioni

Collega all'avvio: quando il decoder si accende, l'ultima VPN usata si collega da sola.

Server DNS: "Dalla VPN" è la scelta più sicura. "Personalizzati" usa i due indirizzi che scrivi. "Non cambiare" tiene quelli della tua rete, e il tuo operatore può vedere quali siti apri.

Mostra indirizzo pubblico: chiede a ipinfo.io (o ip-api.com) quale indirizzo vede internet. Disattivalo se non vuoi questa richiesta.

Le modifiche ai DNS valgono dalla prossima connessione.

Riavvia lo streaming: quando la VPN si collega o si scollega, il canale internet che stai guardando riparte da solo con il nuovo indirizzo.

Avvisi sullo schermo: mentre guardi la TV ti avvisa se la VPN cade e quando torna.

Log di debug: scrive tutto quello che fanno il plugin e OpenVPN. Attivalo solo per cercare un problema. Nomi utente e password non vengono mai scritti.

Cartella dei log: dove si salvano log e rapporti. Se il disco non c'è, si usa /tmp.

## Test e dettagli

Nella schermata principale: 1 test di velocità, 2 dettagli della connessione, 3 test privacy, 4 ping dei server.

Test di velocità: VERDE misura download, upload e ping. BLU confronta la linea senza VPN e con la VPN, poi rimette tutto com'era.

Dettagli della connessione: indirizzo pubblico e locale, tunnel, cifratura, certificati, DNS e traffico, aggiornati ogni 2 secondi.

Test privacy: controlla l'indirizzo visto dai siti, il percorso del traffico, i server DNS e IPv6. La prima volta fallo una volta senza VPN: così il plugin impara a riconoscere il tuo operatore.

Ping: quando possibile si misura con un vero pacchetto OpenVPN. Se il numero manca, il server non risponde ai test, ma può funzionare lo stesso.

## Problemi

Accesso rifiutato: controlla nome utente e password (MENU), maiuscole comprese, e che l'abbonamento sia attivo.

Server non raggiungibile: prova un altro server, o una configurazione TCP al posto di UDP.

Nome del server non trovato: il decoder non ha internet o il suo DNS non risponde. Scollega e controlla la rete.

Certificato non valido: controlla data e ora del decoder, poi scarica di nuovo i file dal fornitore.

Collegato ma lento: scegli un server più vicino. La cifratura è pesante per i decoder più vecchi.

Canali o card non funzionano con la VPN attiva: il fornitore del servizio può bloccare gli indirizzi VPN. Scollega e riprova.

MENU > Log e rapporto: BLU prepara un file senza indirizzi e nomi, per chiedere aiuto sul forum.
