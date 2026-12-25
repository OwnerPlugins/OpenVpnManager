# OpenVpnManager

## Pour commencer

Un VPN envoie le trafic internet de ce récepteur dans un tunnel chiffré vers le serveur choisi. OpenVpnManager fonctionne avec les configurations OpenVPN (.ovpn ou .conf) et WireGuard (.conf), les fichiers donnés par votre fournisseur VPN ou votre routeur.

1. Copiez vos fichiers dans /tmp ou sur une clé USB : .ovpn avec ses certificats, .conf WireGuard, ou le zip du fournisseur.

2. Ouvrez la carte Importer (touche 2 ou CH+) : les fichiers sont trouvés tout seuls. Cochez ceux que vous voulez et appuyez sur VERT.

3. Si demandé, saisissez le nom d'utilisateur et le mot de passe. Chez beaucoup de fournisseurs, ce ne sont PAS ceux du site : cherchez "OpenVPN" ou "configuration manuelle" dans votre compte.

4. Choisissez le VPN et appuyez sur OK. Quand le bouclier est vert, vous êtes connecté.

## Écran principal

À gauche : vos VPN. À droite : la connexion, avec l'adresse vue par internet et son pays.

OK / VERT : connecte ou déconnecte le VPN sélectionné. Si un autre est actif, il est d'abord fermé.

Les cartes en haut : CH+ / CH- ou les touches 1 - 4. Mes VPN, Importer, Tests, Paramètres.

JAUNE : ping des serveurs. BLEU : autres serveurs, sites, identifiants, renommer et supprimer le VPN sélectionné, journaux.

EXIT : ferme cette fenêtre, le VPN reste connecté.

INFO : version, mises à jour et comment soutenir le projet.

Couleurs du bouclier : vert connecté, jaune en cours, rouge erreur, gris éteint.

## Importation

La recherche couvre /tmp, USB, disque dur, /media/hdd/vpn et /etc/openvpn. BLEU : choisir un autre dossier.

OK coche un fichier, JAUNE les coche tous, VERT importe. Si rien n'est coché, VERT importe le fichier sélectionné.

WireGuard n'a besoin que de son fichier .conf : pas de nom d'utilisateur ni de mot de passe, la clé est dedans.

Les certificats et les clés doivent être dans le même dossier que le fichier .ovpn, ou dans le même zip.

Pour importer aussi les identifiants, ajoutez un fichier texte nommé pass.file : nom d'utilisateur sur la première ligne, mot de passe sur la seconde.

Tout est copié dans le décodeur et lisible uniquement par le système : vous pouvez ensuite retirer la clé USB et supprimer les originaux.

Pour votre sécurité, les commandes contenues dans les configurations sont retirées : un fichier venu d'internet ne peut pas lancer de programmes sur le décodeur.

## Autres serveurs

Un fichier du fournisseur vaut pour un seul serveur. Pour en avoir d'autres : BLEU sur le VPN, puis Choisir un autre serveur.

Choisissez le pays, puis le serveur : le plus rapide est en haut. Un nouveau VPN est ajouté, avec les mêmes identifiants ou la même clé, et l'ancien reste.

Fonctionne avec CyberGhost, Proton, NordVPN, Surfshark, Mullvad et IVPN. Pour les autres, téléchargez un autre fichier sur le site et importez-le.

Avec un compte Proton gratuit, seuls les serveurs gratuits sont affichés : sa clé n'ouvre pas les autres.

Les listes viennent du projet public gluetun-servers sur GitHub et sont mises à jour une fois par semaine.

## Sites

Vous choisissez ce qui passe par un VPN : tout, seulement certains sites, ou tout sauf certains sites.

BLEU sur le VPN, puis Sites qui utilisent ce VPN. VERT ajoute un site, OK sur la première ligne change le choix.

Listes plus longues : écrivez-les dans un fichier texte, un site par ligne, copiez-le dans /tmp ou USB et appuyez sur JAUNE.

Avec seulement certains sites, les chaînes et tout le reste gardent la pleine vitesse de votre ligne. Si le VPN tombe, ces sites s'arrêtent : ils n'utilisent jamais la ligne normale.

BLEU vérifie le chemin de chaque site. Un service de streaming utilise souvent plusieurs sites : si une vidéo ne démarre pas, il en manque un dans la liste.

Les applications qui n'utilisent pas le DNS du récepteur ignorent la liste.

## Paramètres

Connexion au démarrage : quand le décodeur démarre, le dernier VPN utilisé se connecte tout seul.

Serveurs DNS : "Du VPN" est le choix le plus sûr. "Personnalisés" utilise les deux adresses saisies. "Ne pas changer" garde ceux de votre réseau, et votre fournisseur d'accès peut voir quels sites vous ouvrez.

Afficher l'adresse publique : demande à ipinfo.io (ou ip-api.com) quelle adresse internet voit. Désactivez-le si vous ne voulez pas de cette requête.

Les changements de DNS s'appliquent à la prochaine connexion.

Relancer le streaming : quand le VPN se connecte ou se déconnecte, la chaîne internet en cours redémarre seule avec la nouvelle adresse.

Avis à l'écran : pendant que vous regardez la TV, signale si le VPN tombe et quand il revient.

Journal de débogage : écrit tout ce que font le plugin et OpenVPN. À activer seulement pour chercher un problème. Les identifiants ne sont jamais écrits.

Dossier des journaux : où sont enregistrés journaux et rapports. Si le disque manque, /tmp est utilisé.

## Tests et détails

Test de débit : VERT mesure téléchargement, envoi et ping. BLEU compare la ligne sans VPN et avec le VPN, puis remet tout en place.

Détails de la connexion : adresses publique et locale, tunnel, chiffrement, certificats, DNS et trafic, mis à jour toutes les 2 secondes.

Test de confidentialité : vérifie l'adresse vue par les sites, le chemin du trafic, les serveurs DNS et IPv6. Faites-le une première fois sans VPN : le plugin apprend ainsi à reconnaître votre fournisseur.

Ping : mesuré si possible avec un vrai paquet OpenVPN. Sans chiffre, le serveur ne répond pas aux tests, mais il peut fonctionner.

## Problèmes

Connexion refusée : vérifiez le nom d'utilisateur et le mot de passe (BLEU), majuscules comprises, et que l'abonnement est actif.

Serveur injoignable : essayez un autre serveur, ou une configuration TCP au lieu d'UDP.

WireGuard ne répond pas : la clé a peut-être expiré ou le serveur a changé. Téléchargez un nouveau fichier chez votre fournisseur. Certains réseaux le bloquent : essayez OpenVPN en TCP.

Nom du serveur introuvable : le décodeur n'a pas internet ou son DNS ne répond pas. Déconnectez et vérifiez le réseau.

Certificat non valide : vérifiez la date et l'heure du décodeur, puis téléchargez à nouveau les fichiers chez le fournisseur.

Connecté mais lent : choisissez un serveur plus proche. Le chiffrement est lourd pour les anciens décodeurs.

Chaînes ou cartes ne fonctionnent pas avec le VPN : le fournisseur du service bloque peut-être les adresses VPN. Déconnectez et réessayez.

Tests > Journaux et rapport : BLEU prépare un fichier sans adresses ni noms, pour demander de l'aide sur le forum.
