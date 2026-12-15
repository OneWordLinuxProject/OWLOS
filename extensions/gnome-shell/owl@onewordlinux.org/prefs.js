// Native GNOME Extension Preferences (opens inside GNOME Extensions / Settings — no standalone app)

import Adw from 'gi://Adw';
import Gio from 'gi://Gio';
import Gtk from 'gi://Gtk';

import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

const PROVIDERS = [
    ['mock', 'Mock (Çevrimdışı Test / Demo)'],
    ['local', 'Yerel Model (Ollama / llama.cpp)'],
    ['byok', 'API Anahtarı (BYOK: OpenAI / Gemini / Anthropic)'],
    ['subscription', 'Abonelik Bağlantısı'],
    ['owlai', 'OWLAI (Waitlist / Abonelik & Kredi Kodu)'],
];

const PRESETS = [
    ['full_agentic', 'Tam Ajantik'],
    ['semi_agentic', 'Yarı Ajantik'],
    ['minimal_agent', 'Minimum Ajan'],
];

function runBridgeSync(args) {
    try {
        const proc = Gio.Subprocess.new(
            ['owl-gnome-bridge', ...args],
            Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_PIPE
        );
        const [, stdout] = proc.communicate_utf8(null, null);
        return JSON.parse((stdout || '{}').trim());
    } catch (_e) {
        return {provider: {kind: 'mock'}, agent: {preset: 'semi_agentic'}};
    }
}

export default class OwlExtensionPreferences extends ExtensionPreferences {
    fillPreferencesWindow(window) {
        const cfg = runBridgeSync(['get-config']);
        const prov = cfg.provider || {};
        const agent = cfg.agent || {};

        const page = new Adw.PreferencesPage({
            title: 'OWLOS AI',
            icon_name: 'starred-symbolic',
        });

        // AI Engine group
        const engineGroup = new Adw.PreferencesGroup({
            title: 'AI Motoru',
            description: 'Tüm GNOME eklentilerinin kullandığı merkezi owld AI motoru.',
        });

        const providerRow = new Adw.ComboRow({title: 'Aktif Sağlayıcı'});
        providerRow.set_model(Gtk.StringList.new(PROVIDERS.map(([, label]) => label)));
        const pIdx = PROVIDERS.findIndex(([k]) => k === (prov.kind || 'mock'));
        if (pIdx >= 0)
            providerRow.set_selected(pIdx);
        engineGroup.add(providerRow);

        const localUrlRow = new Adw.EntryRow({title: 'Yerel Sunucu URL'});
        localUrlRow.set_text(prov.local_url || 'http://127.0.0.1:11434');
        engineGroup.add(localUrlRow);

        const byokKeyRow = new Adw.PasswordEntryRow({title: 'API Anahtarı (BYOK)'});
        byokKeyRow.set_text(prov.byok_api_key || '');
        engineGroup.add(byokKeyRow);

        const owlaiEmailRow = new Adw.EntryRow({title: 'OWLAI Waitlist E-posta'});
        owlaiEmailRow.set_text(prov.owlai_waitlist_email || '');
        engineGroup.add(owlaiEmailRow);

        const owlaiCodeRow = new Adw.PasswordEntryRow({title: 'OWLAI Erişim / Kredi Kodu'});
        owlaiCodeRow.set_text(prov.owlai_access_code || '');
        engineGroup.add(owlaiCodeRow);

        page.add(engineGroup);

        // Agent Preset group
        const presetGroup = new Adw.PreferencesGroup({
            title: 'Ajan Modu',
            description: 'Subiquity kurulumundaki Tam Ajantik / Yarı Ajantik / Minimum Ajan seçimi.',
        });
        const presetRow = new Adw.ComboRow({title: 'Aktif Preset'});
        presetRow.set_model(Gtk.StringList.new(PRESETS.map(([, label]) => label)));
        const prIdx = PRESETS.findIndex(([k]) => k === (agent.preset || 'semi_agentic'));
        if (prIdx >= 0)
            presetRow.set_selected(prIdx);
        presetGroup.add(presetRow);

        const saveBtn = new Gtk.Button({label: 'Kaydet ve owld Servisini Yenile'});
        saveBtn.add_css_class('suggested-action');
        saveBtn.connect('clicked', () => {
            const payload = {
                provider: {
                    kind: PROVIDERS[providerRow.get_selected()][0],
                    local_url: localUrlRow.get_text().trim(),
                    byok_api_key: byokKeyRow.get_text().trim(),
                    owlai_waitlist_email: owlaiEmailRow.get_text().trim(),
                    owlai_access_code: owlaiCodeRow.get_text().trim(),
                },
                agent: {
                    preset: PRESETS[presetRow.get_selected()][0],
                },
            };
            runBridgeSync(['set-config', '--json', JSON.stringify(payload)]);
            window.add_toast(Adw.Toast.new('OWLOS ayarları kaydedildi.'));
        });
        presetGroup.add(saveBtn);

        page.add(presetGroup);
        window.add(page);
    }
}
