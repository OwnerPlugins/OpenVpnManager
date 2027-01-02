# OpenVpnManager

## Başlarken

VPN, bu cihazın internet trafiğini şifreli bir tünelle seçtiğiniz sunucuya gönderir. OpenVpnManager, VPN sağlayıcınızın veya yönlendiricinizin verdiği OpenVPN (.ovpn veya .conf) ve WireGuard (.conf) yapılandırmalarıyla çalışır.

1. Dosyalarınızı /tmp klasörüne veya USB belleğe kopyalayın: sertifikalarıyla .ovpn, WireGuard .conf ya da sağlayıcının zip dosyası.

2. İçe aktar kartını açın (2 tuşu veya CH+): dosyalar kendiliğinden bulunur. İstediklerinizi işaretleyip YEŞİL tuşa basın.

3. İstenirse kullanıcı adını ve parolayı yazın. Birçok sağlayıcıda bunlar web sitesindekiler DEĞİLDİR: hesabınızda "OpenVPN" veya "manuel kurulum" bölümünü arayın.

4. VPN'i seçip OK tuşuna basın. Kalkan yeşilse bağlısınız.

## Ana ekran

Solda: VPN'leriniz. Sağda: bağlantı, internetin gördüğü adres ve ülkesi.

OK / YEŞİL: seçili VPN'i bağlar veya keser. Başka biri etkinse önce o kapatılır.

Üstteki kartlar: CH+ / CH- veya 1 - 4 tuşları. VPN'lerim, İçe aktar, Testler, Ayarlar.

0 tuşu: ping ölçer ve en hızlı VPN'e bağlanır, en az iki favoriniz varsa onların arasından. MAVİ favori işaretler: listenin başında yıldızla kalır.

Duraklatma: bağlı VPN üzerinde MAVİ. Seçtiğiniz dakikalar sonunda kendiliğinden geri gelir.

SARI: sunucuların ping değeri. MAVİ: diğer sunucular, siteler, giriş, seçili VPN'i yeniden adlandırma ve silme, günlükler.

EXIT: bu pencereyi kapatır, VPN bağlı kalır.

INFO: sürüm, güncellemeler ve projeye destek.

Kalkan renkleri: yeşil bağlı, sarı bağlanıyor, kırmızı hata, gri kapalı.

## İçe aktarma

Arama /tmp, USB, sabit disk, /media/hdd/vpn ve /etc/openvpn klasörlerini kapsar. MAVİ: başka klasör seç.

Telefondan veya PC'den: İçe aktar sekmesinin ilk satırı. TV'deki kodu telefonla tarayın veya adresi PC tarayıcısına yazın. Dosyaları seçin, kullanıcı adı ve parolayı yapıştırıp gönderin. Sayfa yalnızca ev ağınızda ve penceresi TV'de açıkken çalışır.

OK bir dosyayı, SARI hepsini işaretler, YEŞİL içe aktarır. İşaret yoksa YEŞİL seçili olanı içe aktarır.

WireGuard yalnızca .conf dosyasını ister: kullanıcı adı ve parola yok, anahtar içindedir.

Sertifikalar ve anahtarlar .ovpn dosyasıyla aynı klasörde veya aynı zip içinde olmalıdır.

Giriş bilgilerini de aktarmak için login.txt adlı bir metin dosyası ekleyin: ilk satırda kullanıcı adı, ikinci satırda parola.

Her şey cihazın içine kopyalanır ve yalnızca sistem okuyabilir: sonra USB belleği çıkarıp asıl dosyaları silebilirsiniz.

Güvenliğiniz için yapılandırmalardaki komutlar kaldırılır: internetten gelen bir dosya cihazda program çalıştıramaz.

## Diğer sunucular

Sağlayıcının bir dosyası tek sunucu içindir. Başkaları için: VPN üzerinde MAVİ, sonra Başka sunucu seç.

Önce ülkeyi, sonra sunucuyu seçin: en hızlısı üsttedir. Aynı giriş veya anahtarla yeni bir VPN eklenir, eskisi kalır.

CyberGhost, Proton, NordVPN, Surfshark, Mullvad ve IVPN ile çalışır. Diğerleri için siteden başka bir dosya indirip içe aktarın.

NordVPN: hesabınızın WireGuard dosyasını içe aktarın ya da telefondan veya bilgisayardan içe aktarmayı açıp bir erişim belirteci yapıştırın: eklenti en yakın sunucuyu kendisi ekler.

Ücretsiz Proton hesabında yalnızca ücretsiz sunucular gösterilir: anahtarı diğerlerini açmaz.

Listeler GitHub'daki açık gluetun-servers projesinden gelir ve haftada bir güncellenir.

## Siteler

VPN'den neyin geçeceğini seçebilirsiniz: her şey, yalnızca bazı siteler veya bazı siteler dışında her şey.

VPN üzerinde MAVİ, sonra Bu VPN'i kullanan siteler. YEŞİL siteleri ekler, ilk satırda OK seçimi değiştirir.

Daha uzun listeler: her satıra bir site gelecek şekilde metin dosyasına yazıp /tmp veya USB'ye kopyalayın. SARI, listenizi paylaşmak için aynı biçimde kaydeder.

Yalnızca bazı sitelerle kanallar ve geri kalan her şey hattınızın tam hızını korur. VPN düşerse bu siteler durur: normal hattı asla kullanmaz.

MAVİ her sitenin hangi yoldan gittiğini denetler. Yayın hizmetleri çoğu zaman birkaç site kullanır: video başlamıyorsa listede biri eksiktir.

Cihazın DNS'ini kullanmayan uygulamalar listeyi dikkate almaz.

## Siteleri bul

İnternetteki bir video birkaç site kullanır ve genellikle yalnızca bir kısmı bilinir. Eklenti onları sizin için bulur: 10 dakika boyunca cihazın istediği her siteyi not eder.

1. Video yalnızca VPN ile çalışıyorsa önce tüm trafik için VPN'e bağlanın.

2. VPN üzerinde MAVİ, Bu VPN'i kullanan siteler, YEŞİL, Bir videodan bul, Evet.

3. Eklentiyi kapatın ve videoyu şimdi başlatın. Zaten açıksa kapatıp yeniden açın: siteler yalnızca başta istenir. Yarım dakika yeterlidir.

4. Aynı pencereye dönüp YEŞİL tuşa basın. En son istenen siteler üsttedir: OK doğru olanları işaretler, YEŞİL ekler.

Hangileri? Hizmetin adı ve video, cdn, live veya stream gibi sözcükler içerenler. Örnek, bir YouTube videosu: youtube.com, googlevideo.com ve ytimg.com.

Hangileri değil? Picon, EPG, hava durumu, cihaz güncellemeleri: yalnızca aynı dakikalarda istendiler.

5. Pencereden çıkın: VPN yeni listeyle yeniden bağlanır. Videoyu deneyin. Başlamıyorsa bir site eksiktir: aramayı yineleyin.

6. Çalıştığında SARI listeyi metin dosyasına kaydeder: paylaşın, başkaları aramak zorunda kalmasın.

Uydu kanalları ve diskteki filmlerle çalışmaz: internet kullanmazlar.

## Kanallar

Bir internet kanalı VPN'i kendiliğinden açabilir: kanalı açın, sonra VPN üzerinde MAVİ, Bu VPN'i açan kanallar ve YEŞİL.

Yalnızca o kanalı veya aynı sunucunun tüm kanallarını seçebilirsiniz. Kanaldan çıkınca VPN kapanır veya önceki VPN geri gelir.

Tüm bir buket de olur: sonradan eklediğiniz kanallar da sayılır.

Tersi: MAVİ, VPN'siz kanallar. Bu kanallardan birini izlerken VPN tüm cihaz için kapalıdır, sonra geri gelir.

## Ayarlar

Açılışta bağlan: cihaz açıldığında son kullanılan VPN kendiliğinden bağlanır.

DNS sunucuları: "VPN'den" en güvenli seçimdir. "Özel", yazdığınız iki adresi kullanır. "Değiştirme", ağınızdakileri korur ve internet sağlayıcınız açtığınız siteleri görebilir.

Genel adresi göster: internetin hangi adresi gördüğünü ipinfo.io (veya ip-api.com) sitesine sorar. Bu isteği istemiyorsanız kapatın.

DNS değişiklikleri bir sonraki bağlantıda geçerli olur.

Yayını yeniden başlat: VPN bağlandığında veya kesildiğinde izlenen internet kanalı yeni adresle kendiliğinden yeniden başlar.

VPN düşerse interneti durdur: VPN geri gelene kadar normal hattınızdan hiçbir şey çıkmaz. Ev ağı çalışmaya devam eder. İnterneti yeniden açmak için: MAVİ, ilk satır veya VPN bağlantısını kesin.

Saatli VPN: VPN bu saatlerde kendiliğinden açılır ve kapanır. SOL / SAĞ: 15 dakika, OK: saat listesi. Elle kapatırsanız bir sonraki sefere kadar kapalı kalır; zaten açıksa sonunda açık kalır.

Beklemede VPN'i kapat: cihaz beklemeye geçince kapanır, açtığınızda geri gelir. Kayıt sırasında açık kalır ve zamanlayıcıdan bir dakika önce hazırdır. Beklemede cihaz normal hattı kullanır.

Ekran bildirimleri: TV izlerken VPN kesilirse ve geri gelirse haber verir.

Hata ayıklama günlüğü: eklentinin ve OpenVPN'in yaptığı her şeyi yazar. Yalnızca sorun ararken açın. Kullanıcı adları ve parolalar asla yazılmaz.

Günlük klasörü: günlüklerin ve raporların kaydedildiği yer. Disk yoksa /tmp kullanılır.

## Yedek

Ayarlar, Her şeyi USB'ye kaydet: VPN'ler, girişler, siteler, kanallar ve ayarlar tek dosyaya yazılır. Yeni imajdan sonra eklentiyi kurup Yedeği geri yükle seçin.

Dosya parolalarınızı ve anahtarlarınızı içerir: kendinize saklayın ve asla yayımlamayın.

## Testler ve ayrıntılar

Hız testi: YEŞİL indirme, yükleme ve pingi ölçer. MAVİ hattı VPN'siz ve VPN ile karşılaştırır, sonra her şeyi eski haline getirir.

Bağlantı ayrıntıları: genel ve yerel adres, tünel, şifreleme, sertifikalar, DNS ve trafik; her 2 saniyede güncellenir.

Gizlilik testi: sitelerin gördüğü adresi, trafiğin yolunu, DNS sunucularını ve IPv6'yı denetler. İlk kez VPN'siz yapın: eklenti sağlayıcınızı böyle tanımayı öğrenir.

Ping: mümkünse gerçek bir OpenVPN paketiyle ölçülür. Sayı yoksa sunucu testlere yanıt vermiyordur, ama çalışabilir.

## Dışarıdan erişim

Yalnızca bu cihaza dışarıdan girmek için kullanılan başka bir VPN, eklentininkiyle birlikte açık kalır. Tüm trafiği alıyorsa ikisi birlikte çalışamaz. İlk denemeyi evden yapın.

OpenVPN ve WireGuard ile, sitelerin her modunda çalışır. Diğer VPN'in sunucusuna her zaman normal hattan ulaşılır: daha sonra başlayabilir, yeniden başlayabilir veya eklentinin VPN'i düşüp internet durduğunda açık kalabilir.

Diğer VPN tüm trafiği alıyorsa eklenti ne yapılacağını sorar. İlk seçenek dışarıdan girenler içindir: ikisi de açık kalır, diğeri yalnızca kendi ağını taşır, internet eklentinin VPN'inden geçer.

Bu cihazın kendisi bir VPN sunucusuysa dışarıya giden yanıtlar eklentinin VPN'inde kaybolabilir: bir kez onay ister. "Yalnızca bu siteler" ile sorun yoktur.

Denemek için telefonu ev Wi-Fi'ında değil, mobil veriyle kullanın.

## Sorunlar

Giriş reddedildi: kullanıcı adını ve parolayı (MAVİ), büyük harfleri ve aboneliğin etkin olduğunu kontrol edin.

Sunucuya ulaşılamıyor: başka bir sunucu ya da UDP yerine TCP yapılandırması deneyin.

WireGuard yanıt vermiyor: anahtarın süresi dolmuş veya sunucu değişmiş olabilir. Sağlayıcınızdan yeni dosya indirin. Bazı ağlar engeller: TCP ile OpenVPN deneyin.

Sunucu adı bulunamadı: cihazın interneti yok veya DNS yanıt vermiyor. Bağlantıyı kesip ağı kontrol edin.

Sertifika geçersiz: cihazın tarih ve saatini kontrol edin, sonra dosyaları sağlayıcıdan yeniden indirin.

IPv6: WireGuard ile, yapılandırmanızda IPv6 adresi varsa ve tüm trafik VPN kullanıyorsa VPN'den geçer. Yalnızca IPv6 adresi olan bir sunucu için hattınızda da IPv6 gerekir.

VPN içinde IPv6: yalnızca WireGuard için. "Hayır" ile VPN, IPv6'yı yalnızca hattınızda varsa kullanır, böylece hiçbir şey korumasız çıkmaz. Hattınızda olmasa da kullanmak için "Evet" seçin. Sonraki bağlantıdan itibaren geçerlidir.

Bağlı ama yavaş: daha yakın bir sunucu seçin. Şifreleme eski cihazlar için ağırdır.

VPN açıkken kanallar veya kartlar çalışmıyor: hizmet sağlayıcı VPN adreslerini engelliyor olabilir. Bağlantıyı kesip yeniden deneyin.

Testler > Günlükler ve rapor: MAVİ, forumda yardım istemek için adres ve ad içermeyen bir dosya hazırlar.
