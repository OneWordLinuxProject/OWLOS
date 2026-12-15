# ARCHITECTURE — OWLOS Sistem Mimarisi

> **Durum:** Faz 1 + Faz 2 + Faz 3 (İlk Paketleme, Plymouth & Subiquity) Uygulandı (Ubuntu 26.04.1 LTS hedefli, Python 3 stdlib + Yerel GNOME Eklentileri)  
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
- **Sağlayıcı Soyutlama (Provider Abstraction):** Üstteki GNOME eklentileri (GNOME Shell, Nautilus, Terminal AI Modu) arkada yerel model mi, BYOK API mi yoksa OWLAI mı çalıştığını bilmez; tek bir yerel `0600` Unix socket JSON-RPC arayüzü üzerinden istek atar.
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

### 2.3. Mevcut Terminalde AI Modu & Güvenli `sudo` Akışı (`owl_terminal_mode`)
- Ayrı bir terminal uygulaması yazmak yerine halihazırdaki GNOME Terminal / Ptyxis içinde doğrudan çalışır (`owl` / `owl "Firefox kur"`).
- Örnek: *"Firefox kur"* → `owld` + `owl-mcpd` komutu (`sudo -A apt-get install -y firefox`) hazırlar → kademeli güvenlik politikası gereği kullanıcı onayı alır → yetki gerektiğinde tek kullanımlık `0600` Unix soketi ve **`SUDO_ASKPASS` köprüsü** aracılığıyla şifreyi doğrudan terminal içinde güvenli biçimde ister (şifre LLM'e, loglara veya kabuk geçmişine asla yazılmaz).

### 2.4. Terminal Hata Ampulü (💡) & `owl-fix`
- `/etc/profile.d/owl-shell-hook.sh` (Bash/Zsh) ile komut çıkış kodunu (`exit code != 0`) izler.
- Hata algılandığında terminalde `💡 [OWL İpucu]` uyarısı gösterir; `owl-fix` ile hata bağlamı `owld`'ye gönderilir → anlaşılır açıklama + onaylı **"Çözüm"** aksiyonu sunulur.

### 2.5. GNOME Shell (`owl@onewordlinux.org`) & Nautilus Eklentisi
- **GNOME Shell Eklentisi:** Hızlı Ayarlar menüsünden Ajan Modu yönetimi, mevcut GNOME Ayarlar (`gnome-control-center`) penceresi odaktayken üst çubukta otomatik beliren **"🦉 Ayarı Özetle"** butonu ve GNOME'un yerleşik Eklenti Ayarları (`prefs.js`).
- **Nautilus (Dosyalar) Eklentisi:** Sağ tık menüsüne **"OWL: Özetle"** aksiyonunu ekler (`/usr/share/nautilus-python/extensions/owl_nautilus_ext.py`).

---

## 3. Kurulum, Markalama ve Dağıtım Mimarisi (Ubuntu 26.04.1 LTS)

- **Subiquity Özelleştirmesi (Çatallamadan):** Resmi `/usr/share/desktop-provision/whitelabel.yaml`, özel OWLOS slaytları ve `/casper/install-sources.yaml` (3 preset: `Minimum Ajan` varsayılan, `Yarı Ajantik`, `Tam Ajantik`) + ilk açılışta tek seferlik modül/motor sihirbazı (`owl-ai-setup`).
- **Plymouth & Logo Markalaması:** Yalnızca özgün `OWL-LOGO.svg` kullanılır; `owlos` Plymouth teması `update-alternatives` ile temiz kurulur ve `apt purge` edildiğinde standart Ubuntu temasına geri döner.
- **Paketleme Stratejisi (Official Flavor Uyumluluğu):**
  - `owlos-desktop` paketi üzerinden tüm çekirdek servisler, GNOME eklentileri, Plymouth teması ve Subiquity varlıkları kurulur; uzun vadede çoklu kaynak paket (`lintian` + `autopkgtest` + Germinate Seed) ve Launchpad/`cdimage` uyumu hedeflenir.

---

## 4. Güvenlik İlkeleri (Kademeli Model)

- **Kademeli Risk Sınıflandırması:** `READ_ONLY` otomatik çalışır; `MUTATING` ve `SUDO_REQUIRED` her zaman açık kullanıcı onayı gerektirir.
- **Şifre İzolasyonu:** `sudo` şifreleri tek kullanımlık `0600` yerel `SUDO_ASKPASS` köprüsüyle alınır; **asla** LLM prompt'una, loglara veya harici ağa gönderilmez.
- **Opt-in Gizlilik:** İlk kurulumda varsayılan preset `Minimum Ajan` olarak gelir; açık kullanıcı onayı olmadan bulut API'lerine veri gönderilmez.
