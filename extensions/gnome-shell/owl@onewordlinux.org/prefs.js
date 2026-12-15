// Native GNOME Extension Preferences (opens inside GNOME Extensions / Settings — no standalone app)

import Adw from 'gi://Adw';
import Gio from 'gi://Gio';
import Gtk from 'gi://Gtk';

import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

const PROVIDERS = [
    ['mock', 'Mock (Offline Demo / Passive)'],
    ['local', 'Local Model (Ollama / llama.cpp)'],
    ['byok', 'API Key (BYOK: OpenAI / Gemini / Anthropic)'],
    ['subscription', 'Connected Subscription'],
    ['owlai', 'OWLAI (Waitlist / Subscription & Credit Code)'],
];

const PRESETS = [
    ['minimal_agent', 'Minimal Agent'],
    ['semi_agentic', 'Semi-Agentic'],
    ['full_agentic', 'Full Agentic'],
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
        return {provider: {kind: 'mock'}, agent: {preset: 'minimal_agent'}};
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

        const engineGroup = new Adw.PreferencesGroup({
            title: 'AI Engine',
            description: 'Central owld provider shared by all OWLOS GNOME extensions.',
        });

        const providerRow = new Adw.ComboRow({title: 'Active Provider'});
        providerRow.set_model(Gtk.StringList.new(PROVIDERS.map(([, label]) => label)));
        const pIdx = PROVIDERS.findIndex(([k]) => k === (prov.kind || 'mock'));
        if (pIdx >= 0)
            providerRow.set_selected(pIdx);
        engineGroup.add(providerRow);

        const localUrlRow = new Adw.EntryRow({title: 'Local Server URL'});
        localUrlRow.set_text(prov.local_url || 'http://127.0.0.1:11434');
        engineGroup.add(localUrlRow);

        const byokKeyRow = new Adw.PasswordEntryRow({title: 'API Key (BYOK)'});
        byokKeyRow.set_text(prov.byok_api_key || '');
        engineGroup.add(byokKeyRow);

        const owlaiEmailRow = new Adw.EntryRow({title: 'OWLAI Waitlist Email'});
        owlaiEmailRow.set_text(prov.owlai_waitlist_email || '');
        engineGroup.add(owlaiEmailRow);

        const owlaiCodeRow = new Adw.PasswordEntryRow({title: 'OWLAI Access / Credit Code'});
        owlaiCodeRow.set_text(prov.owlai_access_code || '');
        engineGroup.add(owlaiCodeRow);

        page.add(engineGroup);

        const presetGroup = new Adw.PreferencesGroup({
            title: 'Agent Mode',
            description: 'Switch between Minimal Agent, Semi-Agentic, and Full Agentic presets.',
        });
        const presetRow = new Adw.ComboRow({title: 'Active Preset'});
        presetRow.set_model(Gtk.StringList.new(PRESETS.map(([, label]) => label)));
        const prIdx = PRESETS.findIndex(([k]) => k === (agent.preset || 'minimal_agent'));
        if (prIdx >= 0)
            presetRow.set_selected(prIdx);
        presetGroup.add(presetRow);

        const saveBtn = new Gtk.Button({label: 'Save & Reload owld'});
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
            window.add_toast(Adw.Toast.new('OWLOS settings saved.'));
        });
        presetGroup.add(saveBtn);

        page.add(presetGroup);
        window.add(page);
    }
}
