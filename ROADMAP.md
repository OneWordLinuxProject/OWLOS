# ROADMAP — OWLOS Yapılacaklar ve Geliştirme Fazları

> **Durum:** Faz 1 + Faz 2 + Faz 3 (İlk `.deb`, Plymouth, Subiquity & 26.04.1 ISO Hattı) tamamlandı; VM testi, Official Flavor kaynak paketleri ve kalan özellik vizyonu sırada.  
> Bu dosya projenin uçtan uca yapılacaklar listesini ve aşamalarını takip eder.

---

## Faz 0: Vizyon, Tasarım ve Teknik Kararlar (Devam Eden Süreç)
- [x] Proje kimliği belirlendi: **OWL (OneWordLinux Project)** / **OWLOS (OneWordLinuxOS)**
- [x] Taban dağıtım belirlendi: **Ubuntu 26.04 LTS** (uzun vadede Ubuntu Official Flavor hedefi)
- [x] AI motoru stratejisi belirlendi: Kullanıcı seçimi (BYOK API, Abonelik, Yerel, gelecek **OWLAI** waitlist/kod)
- [x] Uygulama entegrasyon yaklaşımı belirlendi: WineHQ benzeri dinamik **`owl-mcpd`** çeviri daemon'ı
- [x] Kurulum yaklaşımı belirlendi: **Subiquity** içinde AI bölümü + presetler (*Tam Ajantik / Yarı Ajantik / Minimum Ajan*)
- [ ] Kalan %90'lık özellik vizyonunun soru-cevapla çıkarılıp dokümante edilmesi
- [x] Teknoloji yığınının kesinleştirilmesi (Python 3 stdlib + GTK4/Libadwaita)
- [x] Güvenlik ve izin modelinin (kademeli onay + `SUDO_ASKPASS` köprüsü) netleştirilmesi
- [x] **Eklenti Öncelikli UI Kararı:** Bağımsız OWL uygulamaları yerine mevcut GNOME uygulamalarına eklentiler (GNOME Shell, Nautilus, mevcut Terminalde AI Modu, mevcut GNOME Ayarlar'da "Ayarı Özetle" + AI paneli) yazılması kesinleşti.
- [ ] Preset özellik matrisinin (*Tam Ajantik / Yarı Ajantik / Minimum Ajan*) belirlenmesi (acelesi yok)
- [x] GitHub deposunun oluşturulması (`OneWordLinuxProject/OWLOS`)
- [ ] Açık kaynak lisansının (DFSG/OSI: GPL-3.0 / Apache-2.0 / MIT) seçilip `LICENSE` eklenmesi

---

## Faz 1: Çekirdek Servisler (Core Daemons — MVP)
- [x] `owld` merkezi AI daemon iskeletinin geliştirilmesi
  - [x] Provider soyutlama katmanı (Yerel: Ollama/llama.cpp, BYOK API, Abonelik/OAuth, Mock)
  - [x] OWLAI waitlist kaydı ve gelecek kod/kredi aktivasyonu için hazırlık katmanı
  - [x] Yerel IPC (`0600` Unix Domain Socket JSON-RPC 2.0)
- [x] `owl-mcpd` dinamik çeviri daemon'ı (v0.1)
  - [x] İlk çekirdek adaptörler: APT (paket yönetimi), Shell/Komut yürütme, Dosya okuma/özetleme, Temel GSettings/sistem bilgisi
  - [x] Modüler adaptör yükleme mimarisi (WineHQ benzeri çeviri kuralları)

---

## Faz 2: Mevcut GNOME Uygulamalarına Eklentiler (Sıfır Ayrı Uygulama)
- [x] **GNOME Shell Eklentisi (`owl@onewordlinux.org`) (v0.1)**
  - [x] GNOME Hızlı Ayarlar (Quick Settings) içinde Ajan Modu preset seçimi (*Tam Ajantik / Yarı Ajantik / Minimum Ajan*)
  - [x] Mevcut GNOME Ayarlar (`gnome-control-center`) penceresi odaktayken üst çubukta otomatik beliren **"🦉 Ayarı Özetle"** butonu
  - [x] GNOME yerleşik Eklenti Ayarları (`prefs.js`) içinde AI Motoru (Yerel / BYOK / Abonelik / OWLAI Waitlist & Kod) yapılandırması
- [x] **Mevcut Terminal İçi AI Modu ve Hata Ampulü (`owl_terminal_mode`) (v0.1)**
  - [x] Mevcut GNOME Terminal / Ptyxis içinde doğrudan çalışan AI Modu (`owl` ve `owl "Firefox kur"`)
  - [x] Güvenli inline `sudo` şifre köprüsü (`SUDO_ASKPASS` + `0600` Unix soketi, şifre LLM'den ve geçmişten izole)
  - [x] Hatalı komutlarda 💡 ipucu (`owl-shell-hook.sh`) ve inline **"Çözüm"** akışı (`owl-fix`)
- [x] **Mevcut Dosyalar (Nautilus) Eklentisi (v0.1)**
  - [x] Belgeye sağ tık → **"OWL: Özetle"** aksiyonu (`owl_nautilus`)
  - [x] Hafif Libadwaita özet penceresi (`owl-summarize`)

---

## Faz 3: Kurulum (Subiquity), Plymouth Markalaması ve Ubuntu 26.04.1 Paketleme
- [x] `owlos-desktop_0.1.0_all.deb` paket derleyicisinin ve `update-alternatives` / `prerm` geri alma kurallarının hazırlanması
- [x] **`OWL-LOGO.svg` Markalaması ve Plymouth Açılış Teması (`owlos`)**
  - [x] Şeffaf dairesel rozetli PNG/sprite üreteci (`packaging/branding/generate-assets.py`)
  - [x] Obsidyen + `#D47131` Plymouth açılış teması + LUKS şifre desteği
- [x] **Subiquity (Ubuntu Desktop Installer) Özelleştirmesi (Çatallamadan)**
  - [x] Resmi `/usr/share/desktop-provision/whitelabel.yaml` ve OWLOS kurulum slaytları
  - [x] `/casper/install-sources.yaml` içinde 3 preset (*Minimum Ajan* varsayılan, *Yarı Ajantik*, *Tam Ajantik*)
  - [x] İlk açılışta tek tek özellik ve AI motoru seçimi (`owl-ai-setup`)
- [x] Ubuntu 26.04.1 katmanlı ISO entegrasyon hattının yazılması (`packaging/iso/build-owlos-iso.sh`)
- [ ] Üretilen `owlos-26.04.1-desktop-amd64.iso` dosyasının VM'de (QEMU/KVM) uçtan uca kurulum ve kullanım testleri
- [ ] Debian source package (`debian/control`, `debian/rules`, DEP-5 `debian/copyright`, `lintian`, `autopkgtest`) dönüşümü

---

## Faz 4: Ekosistem, OWLAI ve Official Flavor Yolu
- [ ] `owl-mcpd` adaptör kütüphanesinin genişletilmesi (tarayıcı, ofis, medya, sistem ayarları vb.)
- [ ] Üçüncü parti geliştiriciler için adaptör yazım rehberi ve SDK
- [ ] **OWLAI** platformunun yayına alınması (kredi/abonelik kodu ile doğrudan aktivasyon)
- [ ] Topluluk oluşturma, dokümantasyon, güvenlik denetimi
- [ ] **Ubuntu Official Flavor** başvuru kriterlerine uyum ve değerlendirme süreci
