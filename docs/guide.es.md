# OpenVpnManager

## Primeros pasos

Una VPN envía el tráfico de internet de este receptor por un túnel cifrado hasta el servidor que elijas. OpenVpnManager funciona con configuraciones OpenVPN (.ovpn o .conf) y WireGuard (.conf), los archivos que da tu proveedor de VPN o tu router.

1. Copia tus archivos en /tmp o en una memoria USB: .ovpn con sus certificados, .conf de WireGuard o el zip del proveedor.

2. Abre la tarjeta Importar (tecla 2 o CH+): los archivos se encuentran solos. Marca los que quieras y pulsa VERDE.

3. Si se piden, escribe el usuario y la contraseña. Con muchos proveedores NO son los de la web: busca "OpenVPN" o "configuración manual" en tu cuenta.

4. Elige la VPN y pulsa OK. Cuando el escudo está verde, estás conectado.

## Pantalla principal

Izquierda: tus VPN. Derecha: la conexión, con la dirección que ve internet y su país.

OK / VERDE: conecta o desconecta la VPN seleccionada. Si hay otra activa, antes se cierra.

Las tarjetas de arriba: CH+ / CH- o las teclas 1 - 4. Mis VPN, Importar, Pruebas, Ajustes.

Tecla 0: mide el ping y conecta la VPN más rápida, entre las favoritas si tienes al menos dos. AZUL marca una favorita: queda arriba en la lista, con una estrella.

Pausa: AZUL en la VPN conectada. Tras los minutos que elijas vuelve sola.

AMARILLO: ping de los servidores. AZUL: otros servidores, sitios, acceso, renombrar y borrar la VPN seleccionada, registros.

EXIT: cierra esta ventana, la VPN sigue conectada.

INFO: versión, actualizaciones y cómo apoyar el proyecto.

Colores del escudo: verde conectada, amarillo conectando, rojo error, gris apagada.

## Importar archivos

La búsqueda incluye /tmp, USB, disco duro, /media/hdd/vpn y /etc/openvpn. AZUL: elegir otra carpeta.

Desde el teléfono o el PC: la primera línea de la pestaña Importar. Escanea con el teléfono el código de la TV, o escribe la dirección en el navegador del PC. Elige los archivos, pega usuario y contraseña y envía. La página solo funciona en la red de casa y mientras su ventana está abierta en la TV.

OK marca un archivo, AMARILLO los marca todos, VERDE importa. Si no hay nada marcado, VERDE importa el seleccionado.

WireGuard solo necesita su archivo .conf: sin usuario ni contraseña, la clave está dentro.

Los certificados y las claves deben estar en la misma carpeta que el archivo .ovpn, o en el mismo zip.

Para importar también el acceso, añade un archivo de texto llamado login.txt: usuario en la primera línea, contraseña en la segunda.

Todo se copia dentro del receptor y solo puede leerlo el sistema: después puedes quitar la memoria USB y borrar los originales.

Por tu seguridad se quitan los comandos de las configuraciones: un archivo de internet no puede ejecutar programas en el receptor.

## Otros servidores

Un archivo del proveedor vale para un solo servidor. Para tener otros: AZUL sobre la VPN y luego Elegir otro servidor.

Elige el país y luego el servidor: el más rápido está arriba. Se añade una VPN nueva, con el mismo acceso o la misma clave, y la anterior se queda.

Funciona con CyberGhost, Proton, NordVPN, Surfshark, Mullvad e IVPN. Para los demás, descarga otro archivo de la web e impórtalo.

NordVPN: importa el archivo WireGuard de tu cuenta, o abre la importación desde el teléfono o el PC y pega un token de acceso: el plugin añade solo el servidor más cercano.

Con una cuenta Proton gratuita solo se ven los servidores gratuitos: su clave no abre los demás.

Las listas vienen del proyecto público gluetun-servers en GitHub y se actualizan una vez por semana.

## Sitios

Puedes elegir qué pasa por una VPN: todo, solo algunos sitios o todo menos algunos sitios.

AZUL sobre la VPN y luego Sitios que usan esta VPN. VERDE añade los sitios, OK en la primera fila cambia la elección.

Listas más largas: escríbelas en un archivo de texto, un sitio por línea, y cópialo en /tmp o USB. AMARILLO guarda tu lista igual, para compartirla.

Con solo algunos sitios, los canales y todo lo demás mantienen la velocidad completa de tu línea. Si la VPN cae, esos sitios se paran: nunca usan la línea normal.

AZUL comprueba por dónde pasa cada sitio. Un servicio de streaming suele usar varios sitios: si un vídeo no arranca, falta uno en la lista.

Las aplicaciones que no usan el DNS del receptor ignoran la lista.

## Encontrar los sitios

Un vídeo de internet usa varios sitios, y normalmente solo se conoce una parte. El plugin los encuentra por ti: durante 10 minutos anota cada sitio que pide el receptor.

1. Si el vídeo solo funciona con la VPN, conéctala primero, para todo el tráfico.

2. AZUL sobre la VPN, Sitios que usan esta VPN, VERDE, Encontrarlos con un vídeo, Sí.

3. Cierra el plugin e inicia el vídeo ahora. Si ya estaba abierto, ciérralo y ábrelo otra vez: los sitios solo se piden al principio. Basta medio minuto.

4. Vuelve a la misma ventana y pulsa VERDE. Arriba están los últimos sitios pedidos: OK marca los correctos, VERDE los añade.

¿Cuáles? El nombre del servicio y los que tienen palabras como video, cdn, live o stream. Ejemplo, un vídeo de YouTube: youtube.com, googlevideo.com e ytimg.com.

¿Cuáles no? Picons, EPG, tiempo, actualizaciones del receptor: solo se pidieron en esos mismos minutos.

5. Sal de la ventana: la VPN se conecta de nuevo con la lista nueva. Prueba el vídeo. Si no arranca, falta un sitio: repite la búsqueda.

6. Cuando funcione, AMARILLO guarda la lista en un archivo de texto: compártela y los demás no tendrán que buscar.

No funciona con canales de satélite ni con películas del disco: no usan internet.

## Canales

Un canal de internet puede encender una VPN solo: abre el canal, luego AZUL sobre la VPN, Canales que encienden esta VPN, y VERDE.

Puedes elegir solo ese canal o todos los del mismo servidor. Al salir, la VPN se apaga o vuelve la que tenías antes.

También vale un bouquet entero: cuentan los canales que añadas después.

Lo contrario: AZUL, Canales sin VPN. Mientras ves uno de estos canales la VPN está apagada, para todo el decodificador, y luego vuelve.

## Ajustes

Conectar al arrancar: cuando el receptor arranca, la última VPN usada se conecta sola.

Servidores DNS: "De la VPN" es la opción más segura. "Personalizados" usa las dos direcciones que escribas. "No cambiar" mantiene los de tu red, y tu operador puede ver qué sitios abres.

Mostrar dirección pública: pregunta a ipinfo.io (o ip-api.com) qué dirección ve internet. Desactívalo si no quieres esta consulta.

Los cambios de DNS se aplican en la próxima conexión.

Reiniciar el streaming: cuando la VPN se conecta o se desconecta, el canal de internet que ves arranca de nuevo solo con la nueva dirección.

Parar internet si se cae la VPN: nada sale por la línea normal hasta que vuelva la VPN. La red de casa sigue funcionando. Para volver a abrir internet: AZUL, primera línea, o desconecta la VPN.

VPN por horario: La VPN se enciende y se apaga sola a estas horas. IZQUIERDA / DERECHA: 15 minutos, OK: lista de horas. Si la apagas a mano queda apagada hasta la próxima vez; si ya estaba encendida, al final sigue encendida.

Apagar la VPN en reposo: se apaga cuando el decodificador entra en reposo y vuelve al encenderlo. Durante las grabaciones sigue encendida, y está lista un minuto antes de un temporizador. En reposo se usa la línea normal.

Avisos en pantalla: mientras ves la TV, avisa si la VPN se cae y cuando vuelve.

Registro de depuración: escribe todo lo que hacen el plugin y OpenVPN. Actívalo solo para buscar un problema. Nunca se escriben usuarios ni contraseñas.

Carpeta de registros: donde se guardan registros e informes. Si falta la unidad, se usa /tmp.

## Copia de seguridad

Ajustes, Guardar todo en USB: VPN, accesos, sitios, canales y ajustes van a un solo archivo. Tras una imagen nueva, instala el plugin y elige Recuperar una copia.

El archivo contiene tus contraseñas y claves: guárdalo para ti y no lo publiques nunca.

## Pruebas y detalles

Prueba de velocidad: VERDE mide descarga, subida y ping. AZUL compara la línea sin VPN y con la VPN, y luego lo deja todo como estaba.

Detalles de la conexión: dirección pública y local, túnel, cifrado, certificados, DNS y tráfico, actualizados cada 2 segundos.

Prueba de privacidad: comprueba la dirección que ven los sitios, el camino del tráfico, los servidores DNS e IPv6. Hazla una primera vez sin VPN: así el plugin aprende a reconocer a tu operador.

Ping: si es posible se mide con un paquete OpenVPN real. Si falta el número, el servidor no responde a las pruebas, pero puede funcionar.

## Acceso desde fuera

Otra VPN, usada solo para entrar en este decodificador desde fuera, sigue encendida junto a la del plugin. Si toma todo el tráfico, las dos no pueden estar juntas. Haz la primera prueba desde casa.

Funciona con OpenVPN y con WireGuard, en todos los modos de los sitios. Al servidor de la otra VPN se llega siempre por la línea normal: puede arrancar después, reiniciarse o seguir encendida cuando la VPN del plugin se ha caído e internet está parado.

Si la otra VPN toma todo el tráfico, el plugin pregunta qué hacer. La primera opción es para quien entra desde fuera: las dos siguen encendidas, la otra lleva solo su propia red e internet va por la VPN del plugin.

Si este decodificador es él mismo un servidor VPN, las respuestas a quien está fuera pueden perderse en la VPN del plugin: pide confirmación, una sola vez. Con "Solo estos sitios" no hay problema.

Para probarlo usa el teléfono con datos móviles, no con el Wi-Fi de casa.

## Problemas

Acceso rechazado: comprueba usuario y contraseña (AZUL), también las mayúsculas, y que la suscripción esté activa.

Servidor inaccesible: prueba otro servidor, o una configuración TCP en lugar de UDP.

WireGuard no responde: la clave puede haber caducado o el servidor puede haber cambiado. Descarga un archivo nuevo de tu proveedor. Algunas redes lo bloquean: prueba OpenVPN con TCP.

Nombre del servidor no encontrado: el receptor no tiene internet o su DNS no responde. Desconecta y revisa la red.

Certificado no válido: revisa la fecha y la hora del receptor y vuelve a descargar los archivos del proveedor.

IPv6: con WireGuard va por la VPN cuando tu configuración tiene una dirección IPv6 y todo el tráfico usa la VPN. Un servidor solo con dirección IPv6 necesita IPv6 también en tu línea.

IPv6 en la VPN: solo para WireGuard. Con "No" la VPN usa IPv6 solo si tu línea lo tiene, así nada sale sin protección. Elige "Sí" para tenerlo también cuando tu línea no lo tiene. Vale desde la próxima conexión.

Conectado pero lento: elige un servidor más cercano. El cifrado es pesado para receptores antiguos.

Los canales o las tarjetas no funcionan con la VPN: el proveedor del servicio puede bloquear direcciones VPN. Desconecta y prueba de nuevo.

Pruebas > Registros e informe: AZUL prepara un archivo sin direcciones ni nombres, para pedir ayuda en el foro.
