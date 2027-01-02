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

Tecla 0: mede o ping e liga a VPN mais rápida, entre as favoritas se tiver pelo menos duas. AZUL marca uma favorita: fica no topo da lista, com uma estrela.

Pausa: AZUL na VPN ligada. Depois dos minutos que escolher volta sozinha.

AMARELO: ping dos servidores. AZUL: outros servidores, sites, acesso, mudar o nome e apagar a VPN selecionada, registos.

EXIT: fecha esta janela, a VPN continua ligada.

INFO: versão, atualizações e como apoiar o projeto.

Cores do escudo: verde ligada, amarelo a ligar, vermelho erro, cinzento desligada.

## Importação

A pesquisa inclui /tmp, USB, disco rígido, /media/hdd/vpn e /etc/openvpn. AZUL: escolher outra pasta.

Do telemóvel ou do PC: a primeira linha do separador Importar. Leia com o telemóvel o código da TV, ou escreva o endereço no navegador do PC. Escolha os ficheiros, cole utilizador e palavra-passe e envie. A página só funciona na rede de casa e enquanto a janela está aberta na TV.

OK marca um ficheiro, AMARELO marca todos, VERDE importa. Sem nada marcado, VERDE importa o selecionado.

O WireGuard só precisa do ficheiro .conf: sem utilizador nem palavra-passe, a chave está lá dentro.

Os certificados e as chaves têm de estar na mesma pasta do ficheiro .ovpn, ou no mesmo zip.

Para importar também o acesso, junte um ficheiro de texto chamado login.txt: utilizador na primeira linha, palavra-passe na segunda.

Tudo é copiado para dentro da box e só o sistema pode ler: depois pode retirar a pen USB e apagar os originais.

Para sua segurança, os comandos dentro das configurações são removidos: um ficheiro da internet não pode executar programas na box.

## Outros servidores

Um ficheiro do fornecedor serve para um só servidor. Para ter outros: AZUL sobre a VPN e depois Escolher outro servidor.

Escolha o país e depois o servidor: o mais rápido está em cima. É acrescentada uma nova VPN, com o mesmo acesso ou a mesma chave, e a antiga fica.

Funciona com CyberGhost, Proton, NordVPN, Surfshark, Mullvad e IVPN. Para os outros, descarregue outro ficheiro do site e importe-o.

NordVPN: importe o ficheiro WireGuard da sua conta, ou abra a importação do telefone ou do PC e cole um token de acesso: o plugin adiciona sozinho o servidor mais próximo.

Com uma conta Proton gratuita só aparecem os servidores gratuitos: a chave não abre os outros.

As listas vêm do projeto público gluetun-servers no GitHub e são atualizadas uma vez por semana.

## Sites

Pode escolher o que passa por uma VPN: tudo, só alguns sites ou tudo exceto alguns sites.

AZUL sobre a VPN e depois Sites que usam esta VPN. VERDE acrescenta os sites, OK na primeira linha muda a escolha.

Listas mais longas: escreva-as num ficheiro de texto, um site por linha, e copie-o para /tmp ou USB. AMARELO guarda a sua lista da mesma forma, para a partilhar.

Com só alguns sites, os canais e tudo o resto mantêm a velocidade total da sua linha. Se a VPN cair, esses sites param: nunca usam a linha normal.

AZUL verifica por onde passa cada site. Um serviço de streaming usa muitas vezes vários sites: se um vídeo não começar, falta um na lista.

As aplicações que não usam o DNS do recetor ignoram a lista.

## Encontrar os sites

Um vídeo na internet usa vários sites e normalmente só se conhece uma parte. O plugin encontra-os por si: durante 10 minutos anota cada site pedido pelo recetor.

1. Se o vídeo só funciona com a VPN, ligue-a primeiro, para todo o tráfego.

2. AZUL sobre a VPN, Sites que usam esta VPN, VERDE, Encontrá-los com um vídeo, Sim.

3. Feche o plugin e inicie o vídeo agora. Se já estava aberto, feche-o e abra-o de novo: os sites só são pedidos no início. Basta meio minuto.

4. Volte à mesma janela e prima VERDE. Em cima estão os últimos sites pedidos: OK marca os certos, VERDE acrescenta-os.

Quais? O nome do serviço e os que têm palavras como video, cdn, live ou stream. Exemplo, um vídeo do YouTube: youtube.com, googlevideo.com e ytimg.com.

Quais não? Picons, EPG, meteorologia, atualizações do recetor: só foram pedidos nos mesmos minutos.

5. Saia da janela: a VPN liga-se de novo com a nova lista. Experimente o vídeo. Se não começar falta um site: repita a procura.

6. Quando funcionar, AMARELO guarda a lista num ficheiro de texto: partilhe-a e os outros não terão de procurar.

Não funciona com canais de satélite nem com filmes no disco: não usam a internet.

## Canais

Um canal de internet pode ligar uma VPN sozinho: abra o canal, depois AZUL sobre a VPN, Canais que ligam esta VPN, e VERDE.

Pode escolher só esse canal ou todos os do mesmo servidor. Quando sai do canal, a VPN desliga-se ou volta a que tinha antes.

Também serve um bouquet inteiro: contam os canais que juntar depois.

O contrário: AZUL, Canais sem VPN. Enquanto vê um destes canais a VPN está desligada, para toda a box, e depois volta.

## Definições

Ligar no arranque: quando a box arranca, a última VPN usada liga-se sozinha.

Servidores DNS: "Da VPN" é a escolha mais segura. "Personalizados" usa os dois endereços que escrever. "Não alterar" mantém os da sua rede, e o seu operador pode ver que sites abre.

Mostrar endereço público: pergunta ao ipinfo.io (ou ip-api.com) que endereço a internet vê. Desligue se não quiser este pedido.

As alterações de DNS aplicam-se na próxima ligação.

Reiniciar o streaming: quando a VPN se liga ou desliga, o canal de internet que está a ver recomeça sozinho com o novo endereço.

Parar a internet se a VPN cair: nada sai pela linha normal até a VPN voltar. A rede de casa continua a funcionar. Para reabrir a internet: AZUL, primeira linha, ou desligue a VPN.

VPN por horário: A VPN liga-se e desliga-se sozinha a estas horas. ESQUERDA / DIREITA: 15 minutos, OK: lista das horas. Se a desligar à mão fica desligada até à próxima vez; se já estava ligada, no fim continua ligada.

Desligar a VPN em standby: desliga-se quando a box entra em standby e volta quando a liga. Durante as gravações fica ligada, e está pronta um minuto antes de um temporizador. Em standby a box usa a linha normal.

Avisos no ecrã: enquanto vê TV, avisa se a VPN cair e quando voltar.

Registo de depuração: escreve tudo o que o plugin e o OpenVPN fazem. Ative-o só para procurar um problema. Utilizadores e palavras-passe nunca são escritos.

Pasta dos registos: onde são guardados registos e relatórios. Se faltar o disco, é usado /tmp.

## Cópia de segurança

Definições, Guardar tudo em USB: VPN, acessos, sites, canais e definições vão para um só ficheiro. Depois de uma nova imagem, instale o plugin e escolha Repor uma cópia.

O ficheiro contém as suas palavras-passe e chaves: guarde-o para si e nunca o publique.

## Testes e detalhes

Teste de velocidade: VERDE mede download, upload e ping. AZUL compara a linha sem VPN e com a VPN, e depois repõe tudo como estava.

Detalhes da ligação: endereço público e local, túnel, cifragem, certificados, DNS e tráfego, atualizados a cada 2 segundos.

Teste de privacidade: verifica o endereço visto pelos sites, o caminho do tráfego, os servidores DNS e o IPv6. Faça-o uma primeira vez sem VPN: assim o plugin aprende a reconhecer o seu operador.

Ping: quando possível é medido com um pacote OpenVPN real. Sem número, o servidor não responde aos testes, mas pode funcionar.

## Acesso de fora

Outra VPN, usada só para entrar nesta box de fora, fica ligada junto com a do plugin. Se levar todo o tráfego, as duas não podem estar juntas. Faça o primeiro teste em casa.

Funciona com OpenVPN e com WireGuard, em todos os modos dos sites. O servidor da outra VPN é sempre alcançado pela linha normal: pode arrancar depois, reiniciar ou ficar ligada quando a VPN do plugin caiu e a internet está parada.

Se a outra VPN levar todo o tráfego, o plugin pergunta o que fazer. A primeira escolha é para quem entra de fora: as duas ficam ligadas, a outra leva só a sua própria rede e a internet vai pela VPN do plugin.

Se esta box for ela própria um servidor VPN, as respostas a quem está fora podem perder-se na VPN do plugin: pede confirmação, uma só vez. Com "Só estes sites" não há problema.

Para testar use o telemóvel com dados móveis, não com o Wi-Fi de casa.

## Problemas

Acesso recusado: verifique o utilizador e a palavra-passe (AZUL), incluindo maiúsculas, e se a subscrição está ativa.

Servidor inacessível: experimente outro servidor, ou uma configuração TCP em vez de UDP.

O WireGuard não responde: a chave pode ter expirado ou o servidor pode ter mudado. Descarregue um novo ficheiro do fornecedor. Algumas redes bloqueiam-no: experimente OpenVPN com TCP.

Nome do servidor não encontrado: a box não tem internet ou o seu DNS não responde. Desligue a VPN e verifique a rede.

Certificado inválido: verifique a data e a hora da box e descarregue de novo os ficheiros do fornecedor.

IPv6: com WireGuard vai pela VPN quando a configuração tem um endereço IPv6 e todo o tráfego usa a VPN. Um servidor só com endereço IPv6 precisa de IPv6 também na sua linha.

IPv6 na VPN: só para WireGuard. Com "Não" a VPN usa IPv6 apenas se a sua linha o tiver, assim nada sai sem proteção. Escolha "Sim" para o ter também quando a sua linha não o tem. Vale a partir da próxima ligação.

Ligado mas lento: escolha um servidor mais próximo. A cifragem é pesada para boxes antigas.

Canais ou cartões não funcionam com a VPN: o fornecedor do serviço pode bloquear endereços VPN. Desligue e tente de novo.

Testes > Registos e relatório: AZUL prepara um ficheiro sem endereços nem nomes, para pedir ajuda no fórum.
