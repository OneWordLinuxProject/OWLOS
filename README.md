# OWL — OneWordLinux Project (`OWLOS`)

> **Durum:** Tasarım & Planlama Aşaması (Henüz kodlamaya geçilmedi)  
> **Taban Sistem:** Ubuntu 26.04 LTS (Klasik Ubuntu / GNOME)  
> **Uzun Vadeli Hedef:** Ubuntu Official Flavor

**OWL (OneWordLinux Project)** çatısı altında geliştirilen **OWLOS (OneWordLinuxOS)**; yapay zekâyı sonradan eklenmiş bir sohbet penceresi yerine işletim sisteminin doğal bir katmanı haline getiren, kullanıcıya tek kelimeyle iş yaptırabilen ancak kurulumdan itibaren tam kontrol sunan ajan odaklı bir Linux dağıtımıdır.

---

## Dokümantasyon Haritası

Bu repo şu an mimari ve vizyon dokümantasyonu aşamasındadır. Projeyi devralacak veya katkı verecek **AI modelleri ve geliştiriciler** aşağıdaki sırayla okumalıdır:

1. **[PROJECT_INFO.md](./PROJECT_INFO.md)** — Projenin amacı, felsefesi, kesinleşen kararlar, henüz netleşmemiş (`TBD`) konular ve AI asistanları için çalışma kuralları.
2. **[ARCHITECTURE.md](./ARCHITECTURE.md)** — Teknik mimari: merkezi AI daemon, WineHQ benzeri dinamik `owl-mcpd` çeviri katmanı, AI motoru seçenekleri, masaüstü bileşenleri ve Subiquity kurulum entegrasyonu.
3. **[ROADMAP.md](./ROADMAP.md)** — Aşamalı yapılacaklar listesi (To-Do) ve geliştirme fazları.

---

## Temel İlkeler (Özet)

- **Tek Kelime Felsefesi:** Dosyaya sağ tıklayıp *"Özetle"* demek, terminalde hata çıkınca ampul 💡 simgesinden *"Çözüm"* demek veya sohbette *"Firefox kur"* yazıp kurulumu tamamlamak.
- **Zorunlu Olmayan Ajan (Kullanıcı Kontrolü):** Ubuntu kurulumunda (**Subiquity**) yer alan AI bölümünden **Tam Ajantik**, **Yarı Ajantik**, **Minimum Ajan** presetleri veya tek tek özellik seçimi.
- **WineHQ Benzeri Dinamik MCP Katmanı (`owl-mcpd`):** Her uygulamanın ayrı MCP yazması yerine, AI isteklerini mevcut sistem uygulamalarının anlayacağı dile çeviren dinamik bir daemon.
- **Özgür AI Motoru + OWLAI:** Kullanıcı kendi API anahtarını, aboneliğini, yerel modelini veya ileride çıkacak **OWLAI** (abonelik/kredi kodu) servisini seçebilir.
