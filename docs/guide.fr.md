# OpenVpnManager

## Pour commencer

Un VPN fait passer le trafic internet de ce décodeur dans un tunnel chiffré jusqu'au serveur de votre choix. OpenVpnManager utilise les configurations OpenVPN, c'est-à-dire les fichiers .ovpn ou .conf fournis par votre service VPN ou votre routeur.

1. Copiez vos fichiers dans /tmp ou sur une clé USB : le fichier .ovpn avec ses certificats, ou le zip du fournisseur.

2. Appuyez sur JAUNE (Importer) : les fichiers sont trouvés automatiquement. Cochez ceux que vous voulez et appuyez sur VERT.

3. Si demandé, saisissez le nom d'utilisateur et le mot de passe. Chez beaucoup de fournisseurs, ce ne sont PAS ceux du site : cherchez "OpenVPN" ou "configuration manuelle" dans votre compte.

4. Choisissez le VPN et appuyez sur OK. Quand le bouclier est vert, vous êtes connecté.

## Écran principal

À gauche : vos VPN. À droite : la connexion, avec l'adresse vue par internet et son pays.

OK / VERT : connecte ou déconnecte le VPN sélectionné. Si un autre est actif, il est d'abord fermé.

JAUNE : importer de nouvelles configurations.

BLEU : paramètres.

MENU : identifiants, renommer, supprimer, journal de connexion, guide, informations.

EXIT : ferme cette fenêtre, le VPN reste connecté.

INFO : version, mises à jour et comment soutenir le projet.

Couleurs du bouclier : vert connecté, jaune en cours, rouge erreur, gris éteint.

## Importation

La recherche couvre /tmp, USB, disque dur, /media/hdd/vpn et /etc/openvpn. BLEU : choisir un autre dossier.

OK coche un fichier, JAUNE les coche tous, VERT importe. Si rien n'est coché, VERT importe le fichier sélectionné.

Les certificats et les clés doivent être dans le même dossier que le fichier .ovpn, ou dans le même zip.

Pour importer aussi les identifiants, ajoutez un fichier texte nommé pass.file : nom d'utilisateur sur la première ligne, mot de passe sur la seconde.

Tout est copié dans le décodeur et lisible uniquement par le système : vous pouvez ensuite retirer la clé USB et supprimer les originaux.

Pour votre sécurité, les commandes contenues dans les configurations sont retirées : un fichier venu d'internet ne peut pas lancer de programmes sur le décodeur.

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

Sur l'écran principal : 1 test de débit, 2 détails de la connexion, 3 test de confidentialité, 4 ping des serveurs.

Test de débit : VERT mesure téléchargement, envoi et ping. BLEU compare la ligne sans VPN et avec le VPN, puis remet tout en place.

Détails de la connexion : adresses publique et locale, tunnel, chiffrement, certificats, DNS et trafic, mis à jour toutes les 2 secondes.

Test de confidentialité : vérifie l'adresse vue par les sites, le chemin du trafic, les serveurs DNS et IPv6. Faites-le une première fois sans VPN : le plugin apprend ainsi à reconnaître votre fournisseur.

Ping : mesuré si possible avec un vrai paquet OpenVPN. Sans chiffre, le serveur ne répond pas aux tests, mais il peut fonctionner.

## Problèmes

Identifiants refusés : vérifiez le nom d'utilisateur et le mot de passe (MENU), majuscules comprises, et que l'abonnement est actif.

Serveur injoignable : essayez un autre serveur, ou une configuration TCP au lieu d'UDP.

Nom du serveur introuvable : le décodeur n'a pas internet ou son DNS ne répond pas. Déconnectez et vérifiez le réseau.

Certificat non valide : vérifiez la date et l'heure du décodeur, puis téléchargez à nouveau les fichiers chez le fournisseur.

Connecté mais lent : choisissez un serveur plus proche. Le chiffrement est lourd pour les anciens décodeurs.

Chaînes ou cartes ne fonctionnent pas avec le VPN : le fournisseur du service bloque peut-être les adresses VPN. Déconnectez et réessayez.

MENU > Journaux et rapport : BLEU prépare un fichier sans adresses ni noms, pour demander de l'aide sur le forum.
