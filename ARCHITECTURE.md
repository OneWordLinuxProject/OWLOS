# ARCHITECTURE — OWLOS Sistem Mimarisi (Taslak)

> **Durum:** Faz 1 + Faz 2 MVP Uygulandı (Ubuntu 26.04 LTS hedefli, Python 3 stdlib + GTK4/Libadwaita)  
> **IPC:** `$XDG_RUNTIME_DIR/owl/owld.sock` ve `$XDG_RUNTIME_DIR/owl/owl-mcpd.sock` (`0600` Unix Domain Socket JSON-RPC 2.0)

---

## 1. Genel Katman Diyagramı

```mermaid
flowchart TD
    subgraph UI["GNOME Eklenti Katmanı (Kendi Ayrı Uygulamamız Yok — Mevcut GNOME İçi)"]
        ShellExt["GNOME Shell Eklentisi\n(owl@onewordlinux.org — Hızlı Ayarlar & Bağlamsal Yardım)"]
        Nautilus["Mevcut Dosyalar (Nautilus) Eklentisi\n(Sağ Tık: Özetle vb.)"]
        Term["Mevcut Terminal (GNOME Terminal / Ptyxis)\n(AI Modu + Hata Ampulü 💡 + Çözüm)"]
        GnomeSettings["Mevcut GNOME Ayarlar Entegrasyonu\n('Ayarı Özetle' + OWL AI Paneli)"]
    end

    subgraph CORE["OWL Çekirdek Servisleri (systemd / D-Bus)"]
        OWLD["owld (Merkezi AI Yönlendirici)\nProvider Soyutlama & Yetki Politikası"]
        MCPD["owl-mcpd (Dinamik Çeviri Daemon'ı)\nWineHQ Benzeri MCP -> Linux Çeviri Katmanı"]
    end

    subgraph PROVIDERS["AI Motorları (Kullanıcı Seçimi)"]
        Local["Yerel Modeller\n(Ollama / llama.cpp)"]
        BYOK["API Anahtarı (BYOK)\n(Gemini / OpenAI / Anthropic vb.)"]
        Sub["Abonelik / OAuth"]
        OWLAI["OWLAI Platformu\n(Waitlist -> Kod / Kredi / Abonelik)"]
    end

    subgraph OS["Ubuntu 26.04 Sistem & Uygulama Katmanı"]
        APT["APT / Paket Yönetimi"]
        DBus["D-Bus / GSettings / XDG Portals"]
        Sys["systemd / Shell / Polkit"]
        Apps["Sistem Uygulamaları\n(Dosyalar, Tarayıcı, Ofis vb.)"]
    end

    ShellExt --> OWLD
    Nautilus --> OWLD
    Term --> OWLD
    GnomeSettings --> OWLD

    OWLD --> Local
    OWLD --> BYOK
    OWLD --> Sub
    OWLD --> OWLAI

    OWLD <--> MCPD
    MCPD --> APT
    MCPD --> DBus
    MCPD --> Sys
    MCPD --> Apps
```

---

## 2. Çekirdek Bileşenler

### 2.1. `owld` — Merkezi AI Daemon'ı
Tüm OWLOS uygulamalarının konuştuğu tek merkezi servistir.
- **Sağlayıcı Soyutlama (Provider Abstraction):** Üstteki uygulamalar (Nautilus, Terminal, Chat-Terminal) arkada yerel model mi, BYOK API mi yoksa OWLAI mı çalıştığını bilmez; tek bir yerel API/IPC üzerinden istek atar.
- **Profil / Preset Yönetimi:** Subiquity'de seçilen (ve sonradan değiştirilebilen) aktif modülleri ve ajan seviyesini (*Tam Ajantik / Yarı Ajantik / Minimum Ajan*) yönetir.
- **OWLAI Entegrasyonu:** İlk sürümde waitlist bağlantısı; platform açıldığında lisans/kredi kodu doğrulama ve kota takibi.

### 2.2. `owl-mcpd` — WineHQ Benzeri Dinamik Çeviri Daemon'ı
OWLOS'un en özgün mimari parçasıdır.
- **Problem:** Linux ekosistemindeki yüzlerce mevcut uygulamadan kendi MCP sunucusunu yazmasını beklemek gerçekçi değildir.
- **Çözüm (WineHQ Modeli):** `owl-mcpd`, AI'ın standart MCP/tool çağrılarını dinamik olarak sistem uygulamalarının anlayacağı yerel protokollere çevirir:
  - Sistem ayarları için `GSettings` / `D-Bus`
  - Paket yönetimi için `APT` / `PackageKit`
  - Servis yönetimi için `systemd`
  - Medya ve masaüstü uygulamaları için `MPRIS`, `XDG Portals`, `CLI` adaptörleri ve gerekirse erişilebilirlik (`AT-SPI2`) katmanı
- **Genişletilebilirlik:** Yeni uygulama adaptörleri modüler profiller halinde eklenebilir.

### 2.3. Chat-Terminal Uygulaması & Güvenli `sudo` Akışı
- Ön yüzde sohbet arayüzü, arka planda kontrollü bir PTY (pseudo-terminal) oturumu çalıştırır.
- Örnek: *"Firefox kur"* → `owld` + `owl-mcpd` komutu (`sudo apt install firefox`) belirler → kullanıcı onayı ve yetki gerektiğinde **Polkit veya özel bir `SUDO_ASKPASS` köprüsü** aracılığıyla şifreyi güvenli biçimde doğrudan chat arayüzünde ister (şifre LLM'e asla gönderilmez, yalnızca yerel yetki mekanizmasına iletilir).

### 2.4. Akıllı Terminal (Hata Ampulü 💡)
- Komut çıkış kodunu (`exit code != 0`) ve `stderr` çıktısını izler (shell integration / OSC kodları veya terminal eklentisi ile).
- Hata algılandığında ilgili bloğun yanında ampul 💡 ikonu gösterir.
- Tıklandığında hata bağlamı `owld`'ye gönderilir → açıklayıcı özet + uygulanabilir **"Çözüm"** aksiyonu sunulur.

### 2.5. Nautilus (Dosyalar) Eklentisi
- Ubuntu 26.04'ün varsayılan dosya yöneticisi Nautilus için eklenti (ör. `nautilus-python` veya yerel C/Rust uzantısı).
- Seçili dosya(lar) üzerinde sağ tık menüsüne bağlama duyarlı tek kelimelik aksiyonlar (*Özetle*, vb.) ekler ve sonucu hafif bir arayüzde/bildirimde gösterir.

---

## 3. Kurulum ve Dağıtım Mimarisi (Ubuntu 26.04 LTS)

- **Subiquity Özelleştirmesi:** Ubuntu Desktop Installer (Subiquity) akışına **"OWLOS AI Yapılandırması"** ekranı eklenir.
  - Preset seçimi: `Tam Ajantik` | `Yarı Ajantik` | `Minimum Ajan`
  - Gelişmiş / Özel görünüm: Modül bazlı aç/kapa anahtarları
  - İsteğe bağlı ilk AI motoru seçimi (veya "Kurulumdan sonra ayarla")
- **Paketleme Stratejisi (Official Flavor Uyumluluğu):**
  - Her bileşen ayrı `.deb` paketi olarak paketlenir (`owld`, `owl-mcpd`, `owl-chat-terminal`, `owl-nautilus-ext`, `owl-terminal-helper`, `owlos-settings`).
  - Tüm sistem `owlos-desktop` meta-paketi üzerinden kurulabilir.
  - ISO üretimi için Ubuntu standartlarına uygun `live-build` / `ubuntu-image` hattı hedeflenir.

---

## 4. Güvenlik İlkeleri (Taslak)

- **Şifre İzolasyonu:** `sudo` / Polkit şifreleri chat arayüzünde maskeli yerel bir bileşenle alınır; **asla** LLM prompt'una, loglara veya bulut API'lerine gönderilmez.
- **Açık Onay:** Sistem durumunu değiştiren işlemler (`apt install`, dosya silme, servis yeniden başlatma, terminal "Çözüm" uygulaması) varsayılan olarak açık kullanıcı onayı gerektirir. *(Detaylı izin kademeleri `TBD`.)*
