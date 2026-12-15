<p align="center">
  <img src="./packaging/branding/generated/owl-logo-256.png" width="180" alt="OWLOS Logo" />
</p>

<h1 align="center">OWLOS — OneWordLinuxOS</h1>

<p align="center">
  <strong>OWL (OneWordLinux Project) • Ubuntu OneWord Remix (Ubuntu 26.04 LTS)</strong><br/>
  <em>Her şeyi tek kelimeyle yaptırabilen, mevcut GNOME uygulamalarına eklenti olarak yerleşen, gizlilik ve kullanıcı kontrolü odaklı Linux dağıtımı.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Base-Ubuntu%2026.04%20LTS-D47131?style=flat-square" alt="Ubuntu 26.04 LTS" />
  <img src="https://img.shields.io/badge/Status-Aktif%20Geliştirme%20(MVP%20Hazır)-2ea44f?style=flat-square" alt="Status" />
  <img src="https://img.shields.io/badge/UI-Native%20GNOME%20Extensions-4A86CF?style=flat-square" alt="Native GNOME Extensions" />
  <img src="https://img.shields.io/badge/Core-Python%203%20Stdlib%20(Zero%20PyPI%20Deps)-3776AB?style=flat-square" alt="Python 3 Stdlib" />
  <img src="https://img.shields.io/badge/Goal-Ubuntu%20Official%20Flavor-121216?style=flat-square" alt="Ubuntu Official Flavor Goal" />
</p>

---

## Nedir?

**OWLOS (Ubuntu OneWord Remix)**, yapay zekâyı sisteme sonradan yapıştırılmış bağımsız bir uygulama olarak değil; **mevcut GNOME/Ubuntu masaüstünün içine yerel eklenti olarak yerleşen** doğal bir katman olarak kurgular.

- **Sıfır Ayrı Uygulama İlkesi:** Kendi rakip masaüstü uygulamalarımızı yazmak yerine mevcut GNOME uygulamalarını güçlendiririz.
- **Zorunlu Olmayan Ajan (Opt-in Gizlilik):** Daha kurulum aşamasında (**Subiquity**) kullanıcı **Minimum Ajan**, **Yarı Ajantik** veya **Tam Ajantik** presetlerinden birini seçebilir ya da özellikleri tek tek açıp kapatabilir.
- **Ubuntu Official Flavor Uyumu:** Çekirdek Ubuntu paketleri ve Subiquity çatallanmaz; tüm bileşenler temiz `.deb` paketleri, GNOME eklentileri ve standart sistem katmanları olarak sunulur.

---

## Temel Özellikler

| Bileşen | Ne Yapar? |
| --- | --- |
| **GNOME Shell Eklentisi (`owl@onewordlinux.org`)** | GNOME Hızlı Ayarlar'a (Quick Settings) Ajan Modu menüsü ekler; mevcut **GNOME Ayarlar** penceresi odaktayken üst çubukta otomatik **"🦉 Ayarı Özetle"** butonu gösterir; GNOME'un yerleşik Eklenti Ayarları (`prefs.js`) içinden yapılandırılır. |
| **Mevcut Terminalde AI Modu (`owl` & `owl-fix`)** | Halihazırdaki GNOME Terminal / Ptyxis içinde doğrudan `owl "Firefox kur"` veya interaktif `owl>` modunu çalıştırır. Komut hata verdiğinde 💡 ipucu verir ve tek adımda **Çözüm** önerir. `sudo` şifreleri izole `SUDO_ASKPASS` köprüsüyle alınır ve **asla** LLM'e gönderilmez. |
| **Dosyalar (Nautilus) Eklentisi** | Mevcut GNOME Dosyalar uygulamasında belgelere sağ tıklayınca **"OWL: Özetle"** aksiyonunu ekler. |
| **`owl-mcpd` (WineHQ Benzeri Dinamik Çeviri)** | Her uygulamadan ayrı MCP sunucusu beklemek yerine, AI isteklerini mevcut Linux arayüzlerine (`APT`, dosya sistemi, `GSettings`, kontrollü kabuk) dinamik olarak çeviren modüler daemon. |
| **`owld` (Özgür AI Motoru + OWLAI)** | Sağlayıcıdan bağımsız merkezi AI daemon'ı: **Yerel** (Ollama / llama.cpp), **API Anahtarı (BYOK)** (OpenAI / Gemini / Anthropic), **Abonelik** veya gelecek **OWLAI** platformu (Waitlist & abonelik/kredi kodu). |
| **Subiquity & Plymouth Markalaması** | Subiquity çatallanmadan resmi `whitelabel.yaml`, özel slaytlar, `install-sources.yaml` AI presetleri ve **OWL-LOGO** içeren obsidyen + `#D47131` Plymouth açılış teması. |

---

## Hızlı Başlangıç (Geliştirici & Test)

Gereksinimler: Ubuntu 26.04 / 26.10, Python 3.12+, `python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1` (sıfır harici PyPI paketi).

```bash
# 1. Otomatik test paketini çalıştırın
PYTHONPATH=src pytest -v tests/

# 2. Çekirdek daemon'ları başlatın
PYTHONPATH=src python3 -m owl_mcpd.server &
PYTHONPATH=src python3 -m owld.server &

# 3. Mevcut terminalinizde AI Modu'nu deneyin
PYTHONPATH=src python3 -m owl_terminal_mode.ai_mode "sistem bilgisi"
PYTHONPATH=src python3 -m owl_terminal_mode.ai_mode "Firefox kur"

# 4. Terminal hata ampulü kancasını mevcut kabuğa ekleyin
source src/owl_terminal_mode/owl-shell-hook.sh
```

---

## `.deb` Paketi ve Ubuntu 26.04.1 ISO Üretimi

```bash
# 1. owlos-desktop_0.1.0_all.deb paketini derleyin (root gerekmez)
./packaging/deb/build-deb.sh

# 2. Resmi Ubuntu 26.04.1 Desktop ISO'suna entegre edin (Subiquity + Plymouth + OWL-LOGO + GNOME Eklentileri)
sudo ./packaging/iso/build-owlos-iso.sh /yol/ubuntu-26.04.1-desktop-amd64.iso
```

Ayrıntılı ISO derleme adımları için [packaging/iso/README.md](./packaging/iso/README.md) dosyasına bakın.

---

## Depo Yapısı

```text
OWL/
├── OWL-LOGO.svg                              # Özgün OWLOS baykuş amblemi (vektörel)
├── src/
│   ├── owl_common/                           # Yapılandırma, presetler, kademeli güvenlik, 0600 Unix IPC
│   ├── owld/                                 # Merkezi AI daemon'ı (Local, BYOK, Subscription, OWLAI, Mock)
│   ├── owl_mcpd/                             # WineHQ benzeri dinamik MCP -> Linux çeviri daemon'ı
│   ├── owl_terminal_mode/                    # Mevcut terminal içi AI Modu, askpass köprüsü, 💡 hata ampulü
│   ├── owl_nautilus/                         # Nautilus sağ tık 'OWL: Özetle' eklentisi
│   └── owl_gnome_bridge/                     # GNOME Shell CLI köprüsü & ilk kurulum AI sihirbazı
├── extensions/gnome-shell/
│   └── owl@onewordlinux.org/                 # Yerel GNOME Shell eklentisi (Quick Settings, Ayarı Özetle, prefs.js)
├── packaging/
│   ├── branding/                             # OWL-LOGO PNG/sprite üreteci
│   ├── plymouth/owlos/                       # OWLOS Plymouth açılış teması
│   ├── subiquity/                            # whitelabel.yaml, slaytlar, install-sources.yaml üreteci
│   ├── deb/                                  # owlos-desktop .deb derleyici & GSettings override
│   ├── iso/                                  # Ubuntu 26.04.1 katmanlı ISO derleme hattı
│   └── systemd/                              # owld & owl-mcpd kullanıcı servisleri
└── tests/                                    # Pytest birim ve entegrasyon testleri
```

---

## Dokümantasyon Haritası

Projeye katkı verecek **geliştiriciler ve yapay zeka ajanları** için temel referanslar:

1. **[PROJECT_INFO.md](./PROJECT_INFO.md)** — Vizyon, felsefe, kesinleşen kararlar, `TBD` başlıklar ve **Bölüm 6: Ubuntu Official Flavor & Teknik Uyum Kuralları (Ajan Direktifleri)**.
2. **[ARCHITECTURE.md](./ARCHITECTURE.md)** — Katman diyagramı, `owld` / `owl-mcpd` mimarisi, güvenli `sudo` izolasyonu ve GNOME/Subiquity entegrasyonu.
3. **[ROADMAP.md](./ROADMAP.md)** — Faz 0'dan Faz 4'e kadar tamamlanan ve planlanan kilometre taşları.
