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

AMARILLO: ping de los servidores. AZUL: otros servidores, sitios, acceso, renombrar y borrar la VPN seleccionada, registros.

EXIT: cierra esta ventana, la VPN sigue conectada.

INFO: versión, actualizaciones y cómo apoyar el proyecto.

Colores del escudo: verde conectada, amarillo conectando, rojo error, gris apagada.

## Importar archivos

La búsqueda incluye /tmp, USB, disco duro, /media/hdd/vpn y /etc/openvpn. AZUL: elegir otra carpeta.

OK marca un archivo, AMARILLO los marca todos, VERDE importa. Si no hay nada marcado, VERDE importa el seleccionado.

WireGuard solo necesita su archivo .conf: sin usuario ni contraseña, la clave está dentro.

Los certificados y las claves deben estar en la misma carpeta que el archivo .ovpn, o en el mismo zip.

Para importar también el acceso, añade un archivo de texto llamado pass.file: usuario en la primera línea, contraseña en la segunda.

Todo se copia dentro del receptor y solo puede leerlo el sistema: después puedes quitar la memoria USB y borrar los originales.

Por tu seguridad se quitan los comandos de las configuraciones: un archivo de internet no puede ejecutar programas en el receptor.

## Otros servidores

Un archivo del proveedor vale para un solo servidor. Para tener otros: AZUL sobre la VPN y luego Elegir otro servidor.

Elige el país y luego el servidor: el más rápido está arriba. Se añade una VPN nueva, con el mismo acceso o la misma clave, y la anterior se queda.

Funciona con CyberGhost, Proton, NordVPN, Surfshark, Mullvad e IVPN. Para los demás, descarga otro archivo de la web e impórtalo.

Con una cuenta Proton gratuita solo se ven los servidores gratuitos: su clave no abre los demás.

Las listas vienen del proyecto público gluetun-servers en GitHub y se actualizan una vez por semana.

## Sitios

Puedes elegir qué pasa por una VPN: todo, solo algunos sitios o todo menos algunos sitios.

AZUL sobre la VPN y luego Sitios que usan esta VPN. VERDE añade un sitio, OK en la primera fila cambia la elección.

Listas más largas: escríbelas en un archivo de texto, un sitio por línea, cópialo en /tmp o USB y pulsa AMARILLO.

Con solo algunos sitios, los canales y todo lo demás mantienen la velocidad completa de tu línea. Si la VPN cae, esos sitios se paran: nunca usan la línea normal.

AZUL comprueba por dónde pasa cada sitio. Un servicio de streaming suele usar varios sitios: si un vídeo no arranca, falta uno en la lista.

Las aplicaciones que no usan el DNS del receptor ignoran la lista.

## Ajustes

Conectar al arrancar: cuando el receptor arranca, la última VPN usada se conecta sola.

Servidores DNS: "De la VPN" es la opción más segura. "Personalizados" usa las dos direcciones que escribas. "No cambiar" mantiene los de tu red, y tu operador puede ver qué sitios abres.

Mostrar dirección pública: pregunta a ipinfo.io (o ip-api.com) qué dirección ve internet. Desactívalo si no quieres esta consulta.

Los cambios de DNS se aplican en la próxima conexión.

Reiniciar el streaming: cuando la VPN se conecta o se desconecta, el canal de internet que ves arranca de nuevo solo con la nueva dirección.

Avisos en pantalla: mientras ves la TV, avisa si la VPN se cae y cuando vuelve.

Registro de depuración: escribe todo lo que hacen el plugin y OpenVPN. Actívalo solo para buscar un problema. Nunca se escriben usuarios ni contraseñas.

Carpeta de registros: donde se guardan registros e informes. Si falta la unidad, se usa /tmp.

## Pruebas y detalles

Prueba de velocidad: VERDE mide descarga, subida y ping. AZUL compara la línea sin VPN y con la VPN, y luego lo deja todo como estaba.

Detalles de la conexión: dirección pública y local, túnel, cifrado, certificados, DNS y tráfico, actualizados cada 2 segundos.

Prueba de privacidad: comprueba la dirección que ven los sitios, el camino del tráfico, los servidores DNS e IPv6. Hazla una primera vez sin VPN: así el plugin aprende a reconocer a tu operador.

Ping: si es posible se mide con un paquete OpenVPN real. Si falta el número, el servidor no responde a las pruebas, pero puede funcionar.

## Problemas

Acceso rechazado: comprueba usuario y contraseña (AZUL), también las mayúsculas, y que la suscripción esté activa.

Servidor inaccesible: prueba otro servidor, o una configuración TCP en lugar de UDP.

WireGuard no responde: la clave puede haber caducado o el servidor puede haber cambiado. Descarga un archivo nuevo de tu proveedor. Algunas redes lo bloquean: prueba OpenVPN con TCP.

Nombre del servidor no encontrado: el receptor no tiene internet o su DNS no responde. Desconecta y revisa la red.

Certificado no válido: revisa la fecha y la hora del receptor y vuelve a descargar los archivos del proveedor.

Conectado pero lento: elige un servidor más cercano. El cifrado es pesado para receptores antiguos.

Los canales o las tarjetas no funcionan con la VPN: el proveedor del servicio puede bloquear direcciones VPN. Desconecta y prueba de nuevo.

Pruebas > Registros e informe: AZUL prepara un archivo sin direcciones ni nombres, para pedir ayuda en el foro.
