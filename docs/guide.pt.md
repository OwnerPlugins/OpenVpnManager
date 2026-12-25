# OpenVpnManager

## Primeiros passos

Uma VPN envia o tráfego de internet deste recetor por um túnel cifrado até ao servidor escolhido. O OpenVpnManager funciona com configurações OpenVPN (.ovpn ou .conf) e WireGuard (.conf), os ficheiros dados pelo seu fornecedor de VPN ou pelo router.

1. Copie os ficheiros para /tmp ou para uma pen USB: .ovpn com os certificados, .conf do WireGuard ou o zip do fornecedor.

2. Abra o cartão Importar (tecla 2 ou CH+): os ficheiros são encontrados sozinhos. Marque os que quer e prima VERDE.

3. Se pedido, escreva o utilizador e a palavra-passe. Em muitos fornecedores NÃO são os do site: procure "OpenVPN" ou "configuração manual" na sua conta.

4. Escolha a VPN e prima OK. Quando o escudo está verde, está ligado.

## Ecrã principal

À esquerda: as suas VPN. À direita: a ligação, com o endereço visto pela internet e o seu país.

OK / VERDE: liga ou desliga a VPN selecionada. Se houver outra ativa, é fechada primeiro.

Os cartões em cima: CH+ / CH- ou as teclas 1 - 4. As minhas VPN, Importar, Testes, Definições.

AMARELO: ping dos servidores. AZUL: outros servidores, sites, acesso, mudar o nome e apagar a VPN selecionada, registos.

EXIT: fecha esta janela, a VPN continua ligada.

INFO: versão, atualizações e como apoiar o projeto.

Cores do escudo: verde ligada, amarelo a ligar, vermelho erro, cinzento desligada.

## Importação

A pesquisa inclui /tmp, USB, disco rígido, /media/hdd/vpn e /etc/openvpn. AZUL: escolher outra pasta.

OK marca um ficheiro, AMARELO marca todos, VERDE importa. Sem nada marcado, VERDE importa o selecionado.

O WireGuard só precisa do ficheiro .conf: sem utilizador nem palavra-passe, a chave está lá dentro.

Os certificados e as chaves têm de estar na mesma pasta do ficheiro .ovpn, ou no mesmo zip.

Para importar também o acesso, junte um ficheiro de texto chamado pass.file: utilizador na primeira linha, palavra-passe na segunda.

Tudo é copiado para dentro da box e só o sistema pode ler: depois pode retirar a pen USB e apagar os originais.

Para sua segurança, os comandos dentro das configurações são removidos: um ficheiro da internet não pode executar programas na box.

## Outros servidores

Um ficheiro do fornecedor serve para um só servidor. Para ter outros: AZUL sobre a VPN e depois Escolher outro servidor.

Escolha o país e depois o servidor: o mais rápido está em cima. É acrescentada uma nova VPN, com o mesmo acesso ou a mesma chave, e a antiga fica.

Funciona com CyberGhost, Proton, NordVPN, Surfshark, Mullvad e IVPN. Para os outros, descarregue outro ficheiro do site e importe-o.

Com uma conta Proton gratuita só aparecem os servidores gratuitos: a chave não abre os outros.

As listas vêm do projeto público gluetun-servers no GitHub e são atualizadas uma vez por semana.

## Sites

Pode escolher o que passa por uma VPN: tudo, só alguns sites ou tudo exceto alguns sites.

AZUL sobre a VPN e depois Sites que usam esta VPN. VERDE acrescenta um site, OK na primeira linha muda a escolha.

Listas mais longas: escreva-as num ficheiro de texto, um site por linha, copie-o para /tmp ou USB e prima AMARELO.

Com só alguns sites, os canais e tudo o resto mantêm a velocidade total da sua linha. Se a VPN cair, esses sites param: nunca usam a linha normal.

AZUL verifica por onde passa cada site. Um serviço de streaming usa muitas vezes vários sites: se um vídeo não começar, falta um na lista.

As aplicações que não usam o DNS do recetor ignoram a lista.

## Definições

Ligar no arranque: quando a box arranca, a última VPN usada liga-se sozinha.

Servidores DNS: "Da VPN" é a escolha mais segura. "Personalizados" usa os dois endereços que escrever. "Não alterar" mantém os da sua rede, e o seu operador pode ver que sites abre.

Mostrar endereço público: pergunta ao ipinfo.io (ou ip-api.com) que endereço a internet vê. Desligue se não quiser este pedido.

As alterações de DNS aplicam-se na próxima ligação.

Reiniciar o streaming: quando a VPN se liga ou desliga, o canal de internet que está a ver recomeça sozinho com o novo endereço.

Avisos no ecrã: enquanto vê TV, avisa se a VPN cair e quando voltar.

Registo de depuração: escreve tudo o que o plugin e o OpenVPN fazem. Ative-o só para procurar um problema. Utilizadores e palavras-passe nunca são escritos.

Pasta dos registos: onde são guardados registos e relatórios. Se faltar o disco, é usado /tmp.

## Testes e detalhes

Teste de velocidade: VERDE mede download, upload e ping. AZUL compara a linha sem VPN e com a VPN, e depois repõe tudo como estava.

Detalhes da ligação: endereço público e local, túnel, cifragem, certificados, DNS e tráfego, atualizados a cada 2 segundos.

Teste de privacidade: verifica o endereço visto pelos sites, o caminho do tráfego, os servidores DNS e o IPv6. Faça-o uma primeira vez sem VPN: assim o plugin aprende a reconhecer o seu operador.

Ping: quando possível é medido com um pacote OpenVPN real. Sem número, o servidor não responde aos testes, mas pode funcionar.

## Problemas

Acesso recusado: verifique o utilizador e a palavra-passe (AZUL), incluindo maiúsculas, e se a subscrição está ativa.

Servidor inacessível: experimente outro servidor, ou uma configuração TCP em vez de UDP.

O WireGuard não responde: a chave pode ter expirado ou o servidor pode ter mudado. Descarregue um novo ficheiro do fornecedor. Algumas redes bloqueiam-no: experimente OpenVPN com TCP.

Nome do servidor não encontrado: a box não tem internet ou o seu DNS não responde. Desligue a VPN e verifique a rede.

Certificado inválido: verifique a data e a hora da box e descarregue de novo os ficheiros do fornecedor.

Ligado mas lento: escolha um servidor mais próximo. A cifragem é pesada para boxes antigas.

Canais ou cartões não funcionam com a VPN: o fornecedor do serviço pode bloquear endereços VPN. Desligue e tente de novo.

Testes > Registos e relatório: AZUL prepara um ficheiro sem endereços nem nomes, para pedir ajuda no fórum.
