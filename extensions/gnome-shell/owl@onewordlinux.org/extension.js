// OWLOS GNOME Shell Extension (owl@onewordlinux.org)
// - Adds native OWL Quick Settings menu (Minimal Agent / Semi-Agentic / Full Agentic + Preferences)
// - Watches active window: when GNOME Settings is focused, shows '🦉 Summarize Setting' in the top bar.

import Gio from 'gi://Gio';
import GObject from 'gi://GObject';
import St from 'gi://St';

import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import * as QuickSettings from 'resource:///org/gnome/shell/ui/quickSettings.js';

const GNOME_SETTINGS_WM_CLASSES = new Set([
    'gnome-control-center',
    'org.gnome.Settings',
]);

function runBridgeAsync(args, callback) {
    try {
        const proc = Gio.Subprocess.new(
            ['owl-gnome-bridge', ...args],
            Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_PIPE
        );
        proc.communicate_utf8_async(null, null, (p, res) => {
            try {
                const [, stdout, stderr] = p.communicate_utf8_finish(res);
                if (p.get_successful()) {
                    callback(null, JSON.parse(stdout.trim() || '{}'));
                } else {
                    callback(new Error(stderr || 'owl-gnome-bridge failed'), null);
                }
            } catch (e) {
                callback(e, null);
            }
        });
    } catch (e) {
        callback(e, null);
    }
}

const OwlQuickMenuToggle = GObject.registerClass(
class OwlQuickMenuToggle extends QuickSettings.QuickMenuToggle {
    _init(extensionObject) {
        super._init({
            title: 'OWL AI',
            subtitle: 'Minimal Agent',
            iconName: 'starred-symbolic',
            toggleMode: true,
        });
        this._extension = extensionObject;
        this.checked = true;

        this.menu.setHeader('starred-symbolic', 'OWLOS Agent Mode', 'Native AI layer for GNOME');

        const presets = [
            ['minimal_agent', 'Minimal Agent'],
            ['semi_agentic', 'Semi-Agentic'],
            ['full_agentic', 'Full Agentic'],
        ];
        for (const [key, label] of presets) {
            const item = new PopupMenu.PopupMenuItem(label);
            item.connect('activate', () => {
                runBridgeAsync(['set-preset', key], (err) => {
                    if (!err) {
                        this.subtitle = label;
                        Main.notify('OWLOS', `Agent mode updated: ${label}`);
                    }
                });
            });
            this.menu.addMenuItem(item);
        }

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
        const prefsItem = new PopupMenu.PopupMenuItem('AI Engine & Extension Preferences...');
        prefsItem.connect('activate', () => this._extension.openPreferences());
        this.menu.addMenuItem(prefsItem);
    }
});

const OwlSettingsContextButton = GObject.registerClass(
class OwlSettingsContextButton extends PanelMenu.Button {
    _init() {
        super._init(0.0, 'OWL Summarize Setting', true);
        this._label = new St.Label({
            text: '🦉 Summarize Setting',
            y_align: 2, // Clutter.ActorAlign.CENTER
        });
        this.add_child(this._label);
        this.visible = false;

        this.connect('button-press-event', () => {
            const win = global.display.focus_window;
            const title = win ? (win.get_title() || 'GNOME Settings') : 'GNOME Settings';
            Main.notify('OWLOS', `Summarizing '${title}'...`);
            runBridgeAsync(['summarize-setting', '--title', title], (err, data) => {
                if (err) {
                    Main.notify('OWLOS Error', `Could not reach owld service: ${err.message}`);
                    return;
                }
                Main.notify(`🦉 ${title}`, data.summary || 'Unable to generate summary.');
            });
        });
    }
});

export default class OwlGnomeExtension extends Extension {
    enable() {
        this._indicator = new QuickSettings.SystemIndicator();
        this._toggle = new OwlQuickMenuToggle(this);
        this._indicator.quickSettingsItems.push(this._toggle);
        Main.panel.statusArea.quickSettings.addExternalIndicator(this._indicator);

        this._contextBtn = new OwlSettingsContextButton();
        Main.panel.addToStatusArea('owl-context-button', this._contextBtn, 1, 'right');

        this._focusSignalId = global.display.connect('notify::focus-window', () => {
            this._updateContextVisibility();
        });
        this._updateContextVisibility();
    }

    _updateContextVisibility() {
        const win = global.display.focus_window;
        if (!win) {
            this._contextBtn.visible = false;
            return;
        }
        const wmClass = (win.get_wm_class() || '').toLowerCase();
        const isSettings =
            GNOME_SETTINGS_WM_CLASSES.has(wmClass) ||
            wmClass.includes('control-center') ||
            wmClass.includes('gnome.settings');
        this._contextBtn.visible = isSettings;
    }

    disable() {
        if (this._focusSignalId) {
            global.display.disconnect(this._focusSignalId);
            this._focusSignalId = null;
        }
        if (this._contextBtn) {
            this._contextBtn.destroy();
            this._contextBtn = null;
        }
        if (this._indicator) {
            this._indicator.quickSettingsItems.forEach(item => item.destroy());
            this._indicator.destroy();
            this._indicator = null;
            this._toggle = null;
        }
    }
}
