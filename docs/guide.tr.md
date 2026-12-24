# OpenVpnManager

## Başlarken

VPN, bu cihazın internet trafiğini şifreli bir tünelden seçtiğiniz sunucuya gönderir. OpenVpnManager, VPN sağlayıcınızın veya yönlendiricinizin verdiği .ovpn ya da .conf dosyalarıyla, yani OpenVPN yapılandırmalarıyla çalışır.

1. Dosyalarınızı /tmp klasörüne veya bir USB belleğe kopyalayın: sertifikalarıyla birlikte .ovpn dosyası ya da sağlayıcının zip dosyası.

2. SARI tuşa (İçe aktar) basın: dosyalar kendiliğinden bulunur. İstediklerinizi işaretleyip YEŞİL tuşa basın.

3. İstenirse kullanıcı adını ve parolayı yazın. Birçok sağlayıcıda bunlar web sitesindekiler DEĞİLDİR: hesabınızda "OpenVPN" veya "manuel kurulum" bölümünü arayın.

4. VPN'i seçip OK tuşuna basın. Kalkan yeşilse bağlısınız.

## Ana ekran

Solda: VPN'leriniz. Sağda: bağlantı, internetin gördüğü adres ve ülkesi.

OK / YEŞİL: seçili VPN'i bağlar veya keser. Başka biri etkinse önce o kapatılır.

SARI: yeni yapılandırmaları içe aktarır.

MAVİ: ayarlar.

MENU: giriş bilgileri, yeniden adlandırma, silme, bağlantı günlüğü, kılavuz, bilgi.

EXIT: bu pencereyi kapatır, VPN bağlı kalır.

INFO: sürüm, güncellemeler ve projeye destek.

Kalkan renkleri: yeşil bağlı, sarı bağlanıyor, kırmızı hata, gri kapalı.

## İçe aktarma

Arama /tmp, USB, sabit disk, /media/hdd/vpn ve /etc/openvpn klasörlerini kapsar. MAVİ: başka klasör seç.

OK bir dosyayı, SARI hepsini işaretler, YEŞİL içe aktarır. İşaret yoksa YEŞİL seçili olanı içe aktarır.

Sertifikalar ve anahtarlar .ovpn dosyasıyla aynı klasörde veya aynı zip içinde olmalıdır.

Giriş bilgilerini de aktarmak için pass.file adlı bir metin dosyası ekleyin: ilk satırda kullanıcı adı, ikinci satırda parola.

Her şey cihazın içine kopyalanır ve yalnızca sistem okuyabilir: sonra USB belleği çıkarıp asıl dosyaları silebilirsiniz.

Güvenliğiniz için yapılandırmalardaki komutlar kaldırılır: internetten gelen bir dosya cihazda program çalıştıramaz.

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

Ana ekranda: 1 hız testi, 2 bağlantı ayrıntıları, 3 gizlilik testi, 4 sunucuların pingi.

Hız testi: YEŞİL indirme, yükleme ve pingi ölçer. MAVİ hattı VPN'siz ve VPN ile karşılaştırır, sonra her şeyi eski haline getirir.

Bağlantı ayrıntıları: genel ve yerel adres, tünel, şifreleme, sertifikalar, DNS ve trafik; her 2 saniyede güncellenir.

Gizlilik testi: sitelerin gördüğü adresi, trafiğin yolunu, DNS sunucularını ve IPv6'yı denetler. İlk kez VPN'siz yapın: eklenti sağlayıcınızı böyle tanımayı öğrenir.

Ping: mümkünse gerçek bir OpenVPN paketiyle ölçülür. Sayı yoksa sunucu testlere yanıt vermiyordur, ama çalışabilir.

## Sorunlar

Giriş reddedildi: büyük harfler dahil kullanıcı adını ve parolayı (MENU), ayrıca aboneliğin etkin olduğunu kontrol edin.

Sunucuya ulaşılamıyor: başka bir sunucu ya da UDP yerine TCP yapılandırması deneyin.

Sunucu adı bulunamadı: cihazın interneti yok veya DNS yanıt vermiyor. Bağlantıyı kesip ağı kontrol edin.

Sertifika geçersiz: cihazın tarih ve saatini kontrol edin, sonra dosyaları sağlayıcıdan yeniden indirin.

Bağlı ama yavaş: daha yakın bir sunucu seçin. Şifreleme eski cihazlar için ağırdır.

VPN açıkken kanallar veya kartlar çalışmıyor: hizmet sağlayıcı VPN adreslerini engelliyor olabilir. Bağlantıyı kesip yeniden deneyin.

MENU > Günlükler ve rapor: MAVİ, forumda yardım istemek için adres ve ad içermeyen bir dosya hazırlar.
