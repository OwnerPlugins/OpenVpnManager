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

SARI: sunucuların ping değeri. MAVİ: diğer sunucular, siteler, giriş, seçili VPN'i yeniden adlandırma ve silme, günlükler.

EXIT: bu pencereyi kapatır, VPN bağlı kalır.

INFO: sürüm, güncellemeler ve projeye destek.

Kalkan renkleri: yeşil bağlı, sarı bağlanıyor, kırmızı hata, gri kapalı.

## İçe aktarma

Arama /tmp, USB, sabit disk, /media/hdd/vpn ve /etc/openvpn klasörlerini kapsar. MAVİ: başka klasör seç.

OK bir dosyayı, SARI hepsini işaretler, YEŞİL içe aktarır. İşaret yoksa YEŞİL seçili olanı içe aktarır.

WireGuard yalnızca .conf dosyasını ister: kullanıcı adı ve parola yok, anahtar içindedir.

Sertifikalar ve anahtarlar .ovpn dosyasıyla aynı klasörde veya aynı zip içinde olmalıdır.

Giriş bilgilerini de aktarmak için pass.file adlı bir metin dosyası ekleyin: ilk satırda kullanıcı adı, ikinci satırda parola.

Her şey cihazın içine kopyalanır ve yalnızca sistem okuyabilir: sonra USB belleği çıkarıp asıl dosyaları silebilirsiniz.

Güvenliğiniz için yapılandırmalardaki komutlar kaldırılır: internetten gelen bir dosya cihazda program çalıştıramaz.

## Diğer sunucular

Sağlayıcının bir dosyası tek sunucu içindir. Başkaları için: VPN üzerinde MAVİ, sonra Başka sunucu seç.

Önce ülkeyi, sonra sunucuyu seçin: en hızlısı üsttedir. Aynı giriş veya anahtarla yeni bir VPN eklenir, eskisi kalır.

CyberGhost, Proton, NordVPN, Surfshark, Mullvad ve IVPN ile çalışır. Diğerleri için siteden başka bir dosya indirip içe aktarın.

Ücretsiz Proton hesabında yalnızca ücretsiz sunucular gösterilir: anahtarı diğerlerini açmaz.

Listeler GitHub'daki açık gluetun-servers projesinden gelir ve haftada bir güncellenir.

## Siteler

VPN'den neyin geçeceğini seçebilirsiniz: her şey, yalnızca bazı siteler veya bazı siteler dışında her şey.

VPN üzerinde MAVİ, sonra Bu VPN'i kullanan siteler. YEŞİL site ekler, ilk satırda OK seçimi değiştirir.

Daha uzun listeler: her satıra bir site gelecek şekilde metin dosyasına yazın, /tmp veya USB'ye kopyalayıp SARI tuşa basın.

Yalnızca bazı sitelerle kanallar ve geri kalan her şey hattınızın tam hızını korur. VPN düşerse bu siteler durur: normal hattı asla kullanmaz.

MAVİ her sitenin hangi yoldan gittiğini denetler. Yayın hizmetleri çoğu zaman birkaç site kullanır: video başlamıyorsa listede biri eksiktir.

Cihazın DNS'ini kullanmayan uygulamalar listeyi dikkate almaz.

## Ayarlar

Açılışta bağlan: cihaz açıldığında son kullanılan VPN kendiliğinden bağlanır.

DNS sunucuları: "VPN'den" en güvenli seçimdir. "Özel", yazdığınız iki adresi kullanır. "Değiştirme", ağınızdakileri korur ve internet sağlayıcınız açtığınız siteleri görebilir.

Genel adresi göster: internetin hangi adresi gördüğünü ipinfo.io (veya ip-api.com) sitesine sorar. Bu isteği istemiyorsanız kapatın.

DNS değişiklikleri bir sonraki bağlantıda geçerli olur.

Yayını yeniden başlat: VPN bağlandığında veya kesildiğinde izlenen internet kanalı yeni adresle kendiliğinden yeniden başlar.

Ekran bildirimleri: TV izlerken VPN kesilirse ve geri gelirse haber verir.

Hata ayıklama günlüğü: eklentinin ve OpenVPN'in yaptığı her şeyi yazar. Yalnızca sorun ararken açın. Kullanıcı adları ve parolalar asla yazılmaz.

Günlük klasörü: günlüklerin ve raporların kaydedildiği yer. Disk yoksa /tmp kullanılır.

## Testler ve ayrıntılar

Hız testi: YEŞİL indirme, yükleme ve pingi ölçer. MAVİ hattı VPN'siz ve VPN ile karşılaştırır, sonra her şeyi eski haline getirir.

Bağlantı ayrıntıları: genel ve yerel adres, tünel, şifreleme, sertifikalar, DNS ve trafik; her 2 saniyede güncellenir.

Gizlilik testi: sitelerin gördüğü adresi, trafiğin yolunu, DNS sunucularını ve IPv6'yı denetler. İlk kez VPN'siz yapın: eklenti sağlayıcınızı böyle tanımayı öğrenir.

Ping: mümkünse gerçek bir OpenVPN paketiyle ölçülür. Sayı yoksa sunucu testlere yanıt vermiyordur, ama çalışabilir.

## Sorunlar

Giriş reddedildi: kullanıcı adını ve parolayı (MAVİ), büyük harfleri ve aboneliğin etkin olduğunu kontrol edin.

Sunucuya ulaşılamıyor: başka bir sunucu ya da UDP yerine TCP yapılandırması deneyin.

WireGuard yanıt vermiyor: anahtarın süresi dolmuş veya sunucu değişmiş olabilir. Sağlayıcınızdan yeni dosya indirin. Bazı ağlar engeller: TCP ile OpenVPN deneyin.

Sunucu adı bulunamadı: cihazın interneti yok veya DNS yanıt vermiyor. Bağlantıyı kesip ağı kontrol edin.

Sertifika geçersiz: cihazın tarih ve saatini kontrol edin, sonra dosyaları sağlayıcıdan yeniden indirin.

Bağlı ama yavaş: daha yakın bir sunucu seçin. Şifreleme eski cihazlar için ağırdır.

VPN açıkken kanallar veya kartlar çalışmıyor: hizmet sağlayıcı VPN adreslerini engelliyor olabilir. Bağlantıyı kesip yeniden deneyin.

Testler > Günlükler ve rapor: MAVİ, forumda yardım istemek için adres ve ad içermeyen bir dosya hazırlar.
