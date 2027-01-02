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

Touche 0 : mesure le ping et connecte le VPN le plus rapide, parmi les favoris s'il y en a au moins deux. BLEU marque un favori : il reste en haut de la liste, avec une étoile.

Pause : BLEU sur le VPN connecté. Après les minutes choisies il revient tout seul.

JAUNE : ping des serveurs. BLEU : autres serveurs, sites, identifiants, renommer et supprimer le VPN sélectionné, journaux.

EXIT : ferme cette fenêtre, le VPN reste connecté.

INFO : version, mises à jour et comment soutenir le projet.

Couleurs du bouclier : vert connecté, jaune en cours, rouge erreur, gris éteint.

## Importation

La recherche couvre /tmp, USB, disque dur, /media/hdd/vpn et /etc/openvpn. BLEU : choisir un autre dossier.

Depuis le téléphone ou le PC : la première ligne de l'onglet Importer. Scannez avec le téléphone le code affiché sur la TV, ou écrivez l'adresse dans le navigateur du PC. Choisissez les fichiers, collez identifiant et mot de passe, puis envoyez. La page ne marche que sur le réseau de la maison et tant que sa fenêtre est ouverte sur la TV.

OK coche un fichier, JAUNE les coche tous, VERT importe. Si rien n'est coché, VERT importe le fichier sélectionné.

WireGuard n'a besoin que de son fichier .conf : pas de nom d'utilisateur ni de mot de passe, la clé est dedans.

Les certificats et les clés doivent être dans le même dossier que le fichier .ovpn, ou dans le même zip.

Pour importer aussi les identifiants, ajoutez un fichier texte nommé login.txt : nom d'utilisateur sur la première ligne, mot de passe sur la seconde.

Tout est copié dans le décodeur et lisible uniquement par le système : vous pouvez ensuite retirer la clé USB et supprimer les originaux.

Pour votre sécurité, les commandes contenues dans les configurations sont retirées : un fichier venu d'internet ne peut pas lancer de programmes sur le décodeur.

## Autres serveurs

Un fichier du fournisseur vaut pour un seul serveur. Pour en avoir d'autres : BLEU sur le VPN, puis Choisir un autre serveur.

Choisissez le pays, puis le serveur : le plus rapide est en haut. Un nouveau VPN est ajouté, avec les mêmes identifiants ou la même clé, et l'ancien reste.

Fonctionne avec CyberGhost, Proton, NordVPN, Surfshark, Mullvad et IVPN. Pour les autres, téléchargez un autre fichier sur le site et importez-le.

NordVPN : importez le fichier WireGuard de votre compte, ou ouvrez l'import depuis le téléphone ou le PC et collez un jeton d'accès : le plugin ajoute tout seul le serveur le plus proche.

Avec un compte Proton gratuit, seuls les serveurs gratuits sont affichés : sa clé n'ouvre pas les autres.

Les listes viennent du projet public gluetun-servers sur GitHub et sont mises à jour une fois par semaine.

## Sites

Vous choisissez ce qui passe par un VPN : tout, seulement certains sites, ou tout sauf certains sites.

BLEU sur le VPN, puis Sites qui utilisent ce VPN. VERT ajoute les sites, OK sur la première ligne change le choix.

Listes plus longues : écrivez-les dans un fichier texte, un site par ligne, et copiez-le dans /tmp ou USB. JAUNE enregistre votre liste de la même façon, pour la partager.

Avec seulement certains sites, les chaînes et tout le reste gardent la pleine vitesse de votre ligne. Si le VPN tombe, ces sites s'arrêtent : ils n'utilisent jamais la ligne normale.

BLEU vérifie le chemin de chaque site. Un service de streaming utilise souvent plusieurs sites : si une vidéo ne démarre pas, il en manque un dans la liste.

Les applications qui n'utilisent pas le DNS du récepteur ignorent la liste.

## Trouver les sites

Une vidéo sur internet utilise plusieurs sites, et on n'en connaît souvent qu'une partie. Le plugin les trouve pour vous : pendant 10 minutes il note chaque site demandé par le récepteur.

1. Si la vidéo ne marche qu'avec le VPN, connectez-le d'abord, pour tout le trafic.

2. BLEU sur le VPN, Sites qui utilisent ce VPN, VERT, Les trouver avec une vidéo, Oui.

3. Fermez le plugin et lancez la vidéo maintenant. Si elle était déjà ouverte, fermez-la et rouvrez-la : les sites ne sont demandés qu'au début. Une demi-minute suffit.

4. Revenez dans la même fenêtre et appuyez sur VERT. Les derniers sites demandés sont en haut : OK coche les bons, VERT les ajoute.

Lesquels ? Le nom du service et ceux avec des mots comme video, cdn, live ou stream. Exemple, une vidéo YouTube : youtube.com, googlevideo.com et ytimg.com.

Lesquels non ? Picons, EPG, météo, mises à jour du récepteur : ils ont seulement été demandés pendant les mêmes minutes.

5. Quittez la fenêtre : le VPN se reconnecte avec la nouvelle liste. Essayez la vidéo. Si elle ne démarre pas, il manque un site : refaites la recherche.

6. Quand ça marche, JAUNE enregistre la liste dans un fichier texte : partagez-la, les autres n'auront pas à chercher.

Cela ne marche pas avec les chaînes satellite ni les films sur le disque : ils n'utilisent pas internet.

## Chaînes

Une chaîne internet peut allumer un VPN toute seule : ouvrez la chaîne, puis BLEU sur le VPN, Chaînes qui allument ce VPN, et VERT.

Vous pouvez choisir seulement cette chaîne ou toutes celles du même serveur. Quand vous la quittez, le VPN s'éteint ou celui d'avant revient.

Un bouquet entier convient aussi : les chaînes ajoutées plus tard sont comprises.

Le contraire : BLEU, Chaînes sans VPN. Pendant que vous regardez une de ces chaînes, le VPN est coupé pour tout le décodeur, puis il revient.

## Paramètres

Connexion au démarrage : quand le décodeur démarre, le dernier VPN utilisé se connecte tout seul.

Serveurs DNS : "Du VPN" est le choix le plus sûr. "Personnalisés" utilise les deux adresses saisies. "Ne pas changer" garde ceux de votre réseau, et votre fournisseur d'accès peut voir quels sites vous ouvrez.

Afficher l'adresse publique : demande à ipinfo.io (ou ip-api.com) quelle adresse internet voit. Désactivez-le si vous ne voulez pas de cette requête.

Les changements de DNS s'appliquent à la prochaine connexion.

Relancer le streaming : quand le VPN se connecte ou se déconnecte, la chaîne internet en cours redémarre seule avec la nouvelle adresse.

Arrêter internet si le VPN tombe : rien ne sort par la ligne normale jusqu'au retour du VPN. Le réseau de la maison continue de marcher. Pour rouvrir internet : BLEU, première ligne, ou déconnectez le VPN.

VPN à heures fixes: Le VPN s'allume et s'éteint tout seul à ces heures. GAUCHE / DROITE : 15 minutes, OK : liste des heures. Si vous l'éteignez à la main, il reste éteint jusqu'à la fois suivante ; s'il était déjà allumé, il le reste à la fin.

Éteindre le VPN en veille : il s'éteint quand le décodeur passe en veille et revient quand vous le rallumez. Pendant les enregistrements il reste allumé, et il est prêt une minute avant un timer. En veille le décodeur utilise la ligne normale.

Avis à l'écran : pendant que vous regardez la TV, signale si le VPN tombe et quand il revient.

Journal de débogage : écrit tout ce que font le plugin et OpenVPN. À activer seulement pour chercher un problème. Les identifiants ne sont jamais écrits.

Dossier des journaux : où sont enregistrés journaux et rapports. Si le disque manque, /tmp est utilisé.

## Sauvegarde

Paramètres, Tout enregistrer sur USB : VPN, identifiants, sites, chaînes et réglages vont dans un seul fichier. Après une nouvelle image, installez le plugin et choisissez Remettre une sauvegarde.

Le fichier contient vos mots de passe et vos clés : gardez-le pour vous et ne le publiez jamais.

## Tests et détails

Test de débit : VERT mesure téléchargement, envoi et ping. BLEU compare la ligne sans VPN et avec le VPN, puis remet tout en place.

Détails de la connexion : adresses publique et locale, tunnel, chiffrement, certificats, DNS et trafic, mis à jour toutes les 2 secondes.

Test de confidentialité : vérifie l'adresse vue par les sites, le chemin du trafic, les serveurs DNS et IPv6. Faites-le une première fois sans VPN : le plugin apprend ainsi à reconnaître votre fournisseur.

Ping : mesuré si possible avec un vrai paquet OpenVPN. Sans chiffre, le serveur ne répond pas aux tests, mais il peut fonctionner.

## Accès de l'extérieur

Un autre VPN, utilisé seulement pour entrer dans ce décodeur de l'extérieur, reste actif avec celui du plugin. S'il prend tout le trafic, les deux ne peuvent pas être actifs ensemble. Faites le premier essai depuis la maison.

Cela marche avec OpenVPN et WireGuard, dans tous les modes des sites. Le serveur de l'autre VPN est toujours joint par la ligne normale : il peut démarrer plus tard, redémarrer ou rester actif quand le VPN du plugin est tombé et qu'internet est arrêté.

Si l'autre VPN prend tout le trafic, le plugin demande quoi faire. Le premier choix est pour qui entre de l'extérieur : les deux restent actifs, l'autre ne porte que son propre réseau et internet passe dans le VPN du plugin.

Si ce décodeur est lui-même un serveur VPN, les réponses vers l'extérieur peuvent se perdre dans le VPN du plugin : il demande confirmation, une seule fois. Avec "Seulement ces sites" il n'y a pas de problème.

Pour l'essayer, utilisez le téléphone en données mobiles, pas sur le Wi-Fi de la maison.

## Problèmes

Connexion refusée : vérifiez le nom d'utilisateur et le mot de passe (BLEU), majuscules comprises, et que l'abonnement est actif.

Serveur injoignable : essayez un autre serveur, ou une configuration TCP au lieu d'UDP.

WireGuard ne répond pas : la clé a peut-être expiré ou le serveur a changé. Téléchargez un nouveau fichier chez votre fournisseur. Certains réseaux le bloquent : essayez OpenVPN en TCP.

Nom du serveur introuvable : le décodeur n'a pas internet ou son DNS ne répond pas. Déconnectez et vérifiez le réseau.

Certificat non valide : vérifiez la date et l'heure du décodeur, puis téléchargez à nouveau les fichiers chez le fournisseur.

IPv6 : avec WireGuard il passe dans le VPN quand votre configuration a une adresse IPv6 et que tout le trafic utilise le VPN. Un serveur avec seulement une adresse IPv6 demande IPv6 aussi sur votre ligne.

IPv6 dans le VPN : seulement pour WireGuard. Avec "Non", le VPN utilise IPv6 seulement si votre ligne l'a, ainsi rien ne sort sans protection. Choisissez "Oui" pour l'avoir aussi quand votre ligne ne l'a pas. Valable dès la prochaine connexion.

Connecté mais lent : choisissez un serveur plus proche. Le chiffrement est lourd pour les anciens décodeurs.

Chaînes ou cartes ne fonctionnent pas avec le VPN : le fournisseur du service bloque peut-être les adresses VPN. Déconnectez et réessayez.

Tests > Journaux et rapport : BLEU prépare un fichier sans adresses ni noms, pour demander de l'aide sur le forum.
