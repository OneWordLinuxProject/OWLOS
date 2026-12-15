# PROJECT_INFO — OWL / OWLOS Bağlam Dokümanı

> **Bu dosyanın amacı:** Bu projede çalışacak tüm yapay zeka modellerinin (LLM / Coding Agents) ve geliştiricilerin **OWL (OneWordLinux Project)** ve **OWLOS (OneWordLinuxOS)** vizyonunu, kesinleşmiş kararlarını ve henüz kararlaştırılmamış noktalarını eksiksiz anlamasını sağlamaktır.

---

## 1. Proje Kimliği

- **Çatı Proje:** OWL — OneWordLinux Project
- **İşletim Sistemi:** OWLOS — OneWordLinuxOS
- **Gelecek AI Platformu:** OWLAI (abonelik / kredi tabanlı kendi model platformu)
- **Taban Dağıtım:** **Ubuntu 26.04 LTS** (Klasik Ubuntu / GNOME masaüstü ortamı)
- **Dağıtım Stratejisi:** Klasik Ubuntu 26.04 modifiye edilerek OWLOS oluşturulacak. Uzun vadede **Ubuntu Official Flavor** statüsüne geçebilecek kadar temiz, modüler ve standartlara uygun paketleme hedeflenir.
- **Mevcut Durum:** Aktif geliştirme aşamasında. Faz 1 (`owld`, `owl-mcpd`), Faz 2 (yerel GNOME Shell eklentisi `owl@onewordlinux.org`, Nautilus sağ tık eklentisi, mevcut Terminal içi AI Modu + 💡 hata ampulü) ve Faz 3'ün ilk paketleme/markalama/Subiquity/Plymouth/ISO derleme hattı tamamlandı (`17/17` otomatik test geçiyor). Proje sahibi mevcut açıklananların toplam vizyonun yaklaşık **%10'u** olduğunu belirtmiştir; kalan özellikler aşamalı olarak eklenecektir.

---

## 2. Temel Felsefe

OWLOS, **"her şeyi bir kelimeyle yaptırabildiğimiz, ajan odaklı ama kullanıcıya tam kontrol (minimum ajan seçeneği dahil) sunan"** bir işletim sistemidir.

- Yapay zekâ, sistemin üstüne yapıştırılmış **ayrı bir uygulama değil**; mevcut GNOME/Ubuntu uygulamalarının (Dosyalar/Nautilus, GNOME Terminal, GNOME Ayarlar, GNOME Shell) **içine eklenti olarak yerleşen** doğal bir katmandır.
- **Sıfır Ayrı Uygulama İlkesi:** OWLOS mümkün olduğunca kendi bağımsız GUI uygulamalarını yazmak yerine halihazırdaki GNOME uygulamalarını eklentilerle güçlendirir (ör. mevcut GNOME Ayarlar'da *"Ayarı Özetle"* butonu, mevcut Dosyalar'da *"Özetle"* aksiyonu, mevcut Terminal'de *"AI Modu"*).
- Linux felsefesine sadık kalınır: Kullanıcıya zorla AI dayatılmaz. Kurulum aşamasından itibaren hangi AI özelliklerinin aktif olacağına kullanıcı karar verir.

---

## 3. Kesinleşmiş Temel Özellikler (Mevcut Kapsam)

### 3.1. Dosya Yöneticisi (Nautilus) Entegrasyonu
- Dosyalarda bir belgeye sağ tıklandığında **"Özetle"** gibi doğrudan AI aksiyonları sunulur.
- Kullanıcı belgeyi başka bir uygulamaya kopyalamadan tek tıkla/tek kelimeyle işlem yapabilir.

### 3.2. Akıllı Terminal Hata Yardımı
- Terminalde bir komut hata verdiğinde, ilgili satır/çıktı yanında bir **İpucu (ampul 💡)** işareti belirir.
- Kullanıcı ampule tıkladığında:
  - Hatanın anlaşılır ayrıntılarını görür,
  - Doğrudan uygulayabileceği bir **"Çözüm"** butonu sunulur.

### 3.3. Mevcut Terminalde AI Modu (Ön Yüz AI, Arka Plan Terminal)
- Ayrı bir terminal uygulaması yazmak yerine, **halihazırdaki GNOME Terminal / Ptyxis** içine entegre **AI Modu** sunulur.
- **Örnek Akış:**
  1. Kullanıcı mevcut terminalde AI Modu'na geçip *"Firefox kur"* yazar.
  2. Arka planda `sudo apt install firefox` komutu hazırlanır/başlatılır.
  3. Yetki (`sudo`) gerektiğinde kullanıcıya doğrudan AI sohbet akışı içinde güvenli şekilde şifre sorulur ve işlem tamamlanır.

### 3.4. Mevcut GNOME Ayarlar ve Masaüstü Eklentileri
- Kendi bağımsız ayar uygulamamız yerine mevcut **GNOME Ayarlar (`gnome-control-center`)** ve **GNOME Shell** içine eklentiler yazılır.
- Örnek: Mevcut GNOME Ayarlar'da bir ayarı anlamayan kullanıcı için **"Ayarı Özetle"** butonu/aksiyonu ve GNOME Shell Hızlı Ayarlar / Ayarlar paneli üzerinden AI motoru ve ajan preset yönetimi.

### 3.5. Dinamik Çeviri Daemon'ı (`owl-mcpd` — WineHQ Yaklaşımı)
- **Önemli Karar:** Her uygulamanın ayrı ayrı kendi MCP sunucusunu yazması/taşıması **hedeflenmemektedir**.
- Bunun yerine merkezi ve dinamik bir araç/daemon (`owl-mcpd`) geliştirilmiştir.
- Bu daemon, **WineHQ benzeri bir çeviri/uyumluluk katmanı** gibi çalışır: AI'dan gelen standart MCP/tool isteklerini, sistemdeki mevcut uygulamaların anlayacağı yerel arayüzlere (D-Bus, CLI, GSettings, APT, systemd, XDG Portals vb.) dinamik olarak çevirir.

### 3.6. Esnek AI Motoru Seçimi ve OWLAI
Kullanıcı sistemin AI motorunu kendisi seçer:
1. **API Anahtarı (BYOK):** Kullanıcının kendi API anahtarını girmesi (Gemini, OpenAI, Anthropic vb.).
2. **Abonelik Bağlantısı:** Mevcut AI aboneliklerini kullanabilme.
3. **Yerel (Local) Çalıştırma:** İnternetsiz/yerel modeller (Ollama, llama.cpp vb.).
4. **OWLAI (Kendi Platformumuz):**
   - İlk aşamada kullanıcılar sistem içinden **OWLAI waitlist**'ine kaydolabilir.
   - OWLAI yayınlandığında kullanıcılar platformdan abonelik veya kredi satın alarak edindikleri **kodu sisteme girip** OWL'un kendi modelini doğrudan kullanabilir.

### 3.7. Kurulumda (Subiquity) AI Özelleştirmesi ve Plymouth Açılış Teması
- Ubuntu 26.04'ün kurulum aracı **Subiquity** çatallanmadan, resmi `/usr/share/desktop-provision/whitelabel.yaml`, özel slaytlar ve `/casper/install-sources.yaml` kancalarıyla özelleştirilir.
- Kullanıcı kurulumda **Minimum Ajan** *(varsayılan, opt-in gizlilik)*, **Yarı Ajantik** veya **Tam Ajantik** presetlerinden birini seçebilir ve ilk açılışta modülleri tek tek özelleştirebilir.
- Sistem ve Plymouth açılış temasında yalnızca özgün **`OWL-LOGO.svg`** kullanılır.

---

## 4. Henüz Kararlaştırılmamış Konular (`TBD`)

> **AI Modelleri İçin Not:** Aşağıdaki konularda proje sahibinin onayı olmadan kesin varsayım yapmayın; geliştirme öncesinde mutlaka sorun veya teklif olarak sunun.

- [x] **Teknoloji Yığını (Kesinleşti):** Çekirdek daemon'lar (`owld`, `owl-mcpd`) ve ortak katman (`owl_common`) sıfır harici PyPI bağımlılığıyla **Python 3 standart kütüphanesi**; masaüstü uygulamaları ve Nautilus eklentisi **GTK4 / Libadwaita (`PyGObject`)** ile geliştirilir.
- [x] **Güvenlik ve Yetki Politikası (Kesinleşti):** **Kademeli model** — `READ_ONLY` otomatik çalışır; `MUTATING` ve `SUDO_REQUIRED` her zaman kullanıcı onayı gerektirir. `sudo` şifreleri `0600` yerel Unix soketi + `SUDO_ASKPASS` köprüsüyle chat içinden alınır ve LLM'den tamamen izole edilir.
- [ ] **Preset Detayları:** *Tam Ajantik*, *Yarı Ajantik* ve *Minimum Ajan* presetlerinde hangi modüllerin açık/kapalı olacağı (acelesi yok, ileride detaylandırılacak).
- [ ] **Kalan %90'lık Vizyon:** Diğer masaüstü bileşenleri, sistem çapında kısayollar/launcher, görsel kimlik (tema/ikonlar), sesli komut veya otomasyon özellikleri.
- [ ] **Lisans ve Depo Yapısı:** Açık kaynak lisansı (GPL/MIT/Apache) ve çoklu paket `.deb` build kuralları.

---

## 5. Bu Projede Çalışacak AI Modelleri İçin Kurallar

1. **Taban Sadakati:** Her tasarım ve paketleme kararı **Ubuntu 26.04 LTS (GNOME / Wayland)** ve potansiyel **Ubuntu Official Flavor** uyumluluğu gözetilerek yapılmalıdır.
2. **Eklenti Öncelikli Mimari (Kendi Uygulamamız Yok):** Bağımsız rakip GUI uygulamaları yazmak yerine mevcut GNOME uygulamalarına (Nautilus, GNOME Terminal, GNOME Ayarlar, GNOME Shell) eklenti ve modüller geliştirilmelidir. Ubuntu çekirdek dosyalarını kirletmek yerine `.deb` paketleri, GNOME Shell/Nautilus eklentileri, systemd servisleri ve meta-paket (`owlos-desktop`) yaklaşımı tercih edilmelidir.
3. **Sağlayıcı Bağımsızlık:** Hiçbir uygulama tek bir LLM sağlayıcısına sabitlenmemelidir; tüm AI çağrıları merkezi AI servisi üzerinden soyutlanmalıdır.
4. **Varsayım Yapmama:** Bölüm 4'teki `TBD` maddeleri netleşmeden büyük mimari kod yazımına geçilmemelidir.
5. **Doküman Güncelliği:** Yeni bir tasarım kararı alındığında `PROJECT_INFO.md`, `ARCHITECTURE.md` ve `ROADMAP.md` güncel tutulmalıdır.


---

## 6. Ubuntu Official Flavor & Teknik Uyum Kuralları (Ajan Direktifleri)

Bu projede kod yazan, mimari tasarlayan veya paketleme yapan tüm AI ajanları, projenin uzun vadede **Ubuntu Official Flavor** statüsüne kabul edilebilmesi için aşağıdaki kurallara **istisnasız** uymak zorundadır:

### 6.1. Marka, İsimlendirme ve Görsel Kimlik (Trademark)
- **Logo Yasağı:** Canonical'dan resmi Official Flavor onayı alınana kadar Ubuntu'nun "Circle of Friends" (Arkadaş Çemberi) amblemi —rengi değiştirilmiş, düzenlenmiş veya türetilmiş olsa dahi— **kesinlikle** kullanılmayacaktır. Sistemde yalnızca özgün **OWL (Baykuş)** logosu ve varlıkları kullanılır.
- **İsimlendirme:** Geçiş ve topluluk (Remix) aşamasında paket, arayüz ve dokümanlarda proje adı **"OWLOS"** veya **"Ubuntu OneWord Remix"** olarak konumlandırılır. Resmi onay alınmadan doğrudan "Ubuntu OneWord" adı kullanılmaz.
- **Sistem İçi Kimlik:** `/etc/os-release` ve Plymouth açılış teması gibi sistem dosyaları, Ubuntu'nun temel kimliğini bozmadan temiz bir dağıtım katmanı (overlay/paket) olarak yapılandırılır.

### 6.2. %100 Resmi Ubuntu Arşivi ve Paketleme Standartları
- **Harici Depo/PPA Yasağı (Hedef):** Geliştirme/Remix aşamasında PPA kullanılabilir; ancak nihai Official Flavor ISO'sunda yer alacak **tüm paketler** (`owld`, `owl-mcpd`, GNOME eklentileri vb.) Ubuntu'nun resmi arşivine (`main` veya `universe`) kabul edilebilir standartta olmalıdır. Kurulum sırasında harici PPA, üçüncü parti `.deb` veya `pip install` / `curl | bash` gibi yöntemlerle bağımlılık çekilmemelidir.
- **Debian Policy & Lintian Uyumu:** Her bileşen ayrı ve temiz bir kaynak paket (source package) olarak hazırlanmalı, `debian/control`, `debian/rules`, `debian/copyright` (DEP-5 formatında) dosyaları eksiksiz olmalı ve `lintian` denetiminden kritik hata/uyarı olmadan geçmelidir.
- **Seed ve Meta-Paket Mimarisi:** Dağıtımın paket listesi manuel scriptlerle değil, Ubuntu'nun resmi **Germinate (Seed)** sistemiyle uyumlu olacak şekilde yönetilmeli ve tüm masaüstü deneyimi tek bir meta-paket (`owlos-desktop`) üzerinden kurulabilir olmalıdır.
- **Sıfır Harici PyPI Bağımlılığı:** Python bileşenleri (`owld`, `owl-mcpd`, `owl_common`) yalnızca Python 3 standart kütüphanesini veya Ubuntu 26.04 resmi depolarında halihazırda bulunan `python3-*` paketlerini kullanmalıdır.

### 6.3. Çekirdek Sistem ve Subiquity Bütünlüğü
- **Çekirdek Paketleri Çatallama (Fork) Yasağı:** Ubuntu'nun çekirdek (kernel), `systemd`, `apt`, `snapd`, `gnome-shell` veya `nautilus` paketleri **çatallanmayacaktır**. Tüm OWLOS özellikleri mevcut sistemin üzerine eklenti (extension), D-Bus servisi, systemd birimi veya konfigürasyon paketi olarak entegre edilir.
- **Subiquity Kurulum Entegrasyonu:** Ubuntu Desktop Installer (Subiquity) çatallanmamalıdır. OWLOS AI yapılandırma ekranı (*Tam Ajantik / Yarı Ajantik / Minimum Ajan*), ana Subiquity/Flutter kurulum akışına modüler bir eklenti veya yapılandırma adımı olarak tasarlanmalıdır.

### 6.4. Altyapı ve ISO Derleme Uyumluluğu
- **Standart Derleme Hattı:** Özel/kapalı bash scriptleriyle ISO üretmek yerine, Ubuntu'nun resmi derleme altyapısı (**Launchpad** ve **`cdimage`**) ile uyumlu **`livecd-rootfs`** / **`ubuntu-image`** standartları gözetilmelidir.
- **Sürüm Yükseltme (Upgrade Path):** Sistem, bir Ubuntu sürümünden diğerine (`do-release-upgrade`) sorunsuz geçiş yapabilecek şekilde tasarlanmalı; sistem dosyalarında yükseltmeyi kıracak manuel dosya değişiklikleri (file overrides) yapılmamalıdır.

### 6.5. Güvenlik, Gizlilik ve Yetki Politikası
- **Varsayılan Gizlilik (Opt-in):** İlk kurulumda kullanıcı açık onay vermeden hiçbir veri dış bulut API'lerine (BYOK, abonelik veya OWLAI) gönderilmemelidir. Varsayılan davranış yerel işlem veya pasif (`Minimum Ajan`) mod olmalıdır.
- **Yetki İzolasyonu:** `sudo` ve sistem değişiklikleri için Polkit veya izole `SUDO_ASKPASS` köprüsü kullanılmalı; kullanıcı şifreleri ve hassas sistem bilgileri asla LLM bağlamına, loglara veya harici ağa sızdırılmamalıdır.
- **AppArmor / Sandbox Uyumu:** `owld` ve `owl-mcpd` servisleri en az yetki ilkesiyle (least privilege) çalışmalı ve Ubuntu'nun varsayılan AppArmor güvenlik profilleriyle çakışmamalıdır.

### 6.6. Açık Kaynak Lisansı (DFSG & OSI)
- **Zorunlu Özgür Lisans:** Ubuntu arşivine girecek tüm OWLOS istemci kodları, daemon'lar ve eklentiler **DFSG (Debian Free Software Guidelines)** ve **OSI** onaylı özgür bir lisansla (ör. `GPL-3.0-or-later`, `Apache-2.0` veya `MIT`) lisanslanmalıdır.
- **Ticari Servis Ayrımı:** Gelecekteki **OWLAI** platformunun sunucu tarafı kapalı/ticari olabilir; ancak işletim sistemi içinde çalışan istemci ve arayüz kodları %100 açık kaynak ve özgür yazılımlarla (ör. Ollama/llama.cpp) bağımsız çalışabilir olmalıdır.

### 6.7. Kalite Güvence (QA) ve Test
- **Otomatik Testler (`autopkgtest`):** Yazılan her çekirdek paket için Debian/Ubuntu standartlarına uygun `debian/tests` (`autopkgtest`) birim ve entegrasyon testleri eklenmelidir.
- **Geriye Dönük Temizlik:** Bir OWLOS paketi sistemden kaldırıldığında (`apt purge`), standart Ubuntu GNOME deneyimi hiçbir kalıntı veya bozulma olmadan çalışmaya devam etmelidir.
