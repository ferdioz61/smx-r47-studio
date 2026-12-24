"""Basit ve hafif TR / EN çoklu dil desteği (settings.json'da saklanır)."""

from __future__ import annotations

import json
import os
from typing import Dict

SETTINGS_PATH = os.path.expanduser("~/.config/smx-r47-studio/settings.json")

STRINGS: Dict[str, Dict[str, str]] = {
    "tr": {
        # Pencere & üst/alt çubuk
        "device_label": "Cihaz:",
        "device_searching": "Aranıyor...",
        "device_disconnected": "Bağlı değil (30fa:1040)",
        "perm_rw": "okunur/yazılır",
        "perm_ro": "izin gerekli",
        "profile_label": "Profil:",
        "lang_label": "Dil:",
        "dry_run": "Güvenli Simülasyon (Dry-Run)",
        "tab_lighting": "Aydınlatma (LED)",
        "tab_dpi": "DPI ve Hız",
        "tab_buttons": "Tuş Atamaları",
        "tab_macros": "Makrolar",
        "tab_settings": "Ayarlar ve Günlük",
        "btn_read_device": "Cihazdan Oku",
        "btn_read_device_tip": "Cihaz EEPROM'undan salt-okunur ayarları okur",
        "btn_reset": "Varsayılana Sıfırla",
        "btn_preview": "Cihazda Önizle",
        "btn_preview_long": "Cihazda Önizle (EEPROM'a Yazmaz)",
        "btn_preview_tip": "EEPROM'a yazmadan geçici LED önizleme paketi gönderir",
        "btn_apply": "Uygula (EEPROM'a Yaz)",
        "msg_loaded_device": "Cihazdaki güncel ayarlar otomatik okundu (salt-okunur).",
        "msg_dry_on": "AÇIK (cihaza yazılmayacak)",
        "msg_dry_off": "KAPALI (gerçek cihaz)",
        "msg_dry_status": "Güvenli Simülasyon: {state}",
        "msg_preview_ok": "Canlı LED önizlemesi gönderildi (EEPROM'a yazılmadı).",
        "msg_preview_err": "Önizleme Hatası",
        "msg_read_ok": "Cihazdan salt-okunur EEPROM verisi okundu.",
        "msg_read_err": "Okuma Hatası",
        "msg_left_title": "Sol Tık Eksik",
        "msg_left_body": "Hiçbir tuşa Sol Tık atanmamış! Devam etmek istiyor musun?",
        "msg_apply_title": "Değişiklikleri Uygula",
        "msg_apply_body": "'{name}' profili SMX-R47 EEPROM'una yazılsın mı?\n(0x0000..0x0007 başlık bölgesi güvenlik kilidiyle korunmaktadır.)",
        "msg_apply_dry": "Simülasyon tamamlandı (Dry-Run).",
        "msg_apply_ok": "Profil cihaza uygulandı!",
        "msg_apply_err": "Uygulama Hatası",
        "msg_reset_ok": "Profil varsayılan değerlere döndürüldü.",
        "msg_one_profile": "En az bir profil kalmalıdır.",
        "msg_exported": "Profil dışa aktarıldı: {path}",
        "msg_imported": "Profil içe aktarıldı: {name}",
        "msg_restore_missing_title": "Bulunamadı",
        "msg_restore_missing_body": "Fabrika yedeği bulunamadı:\n{path}",
        "msg_restore_title": "Fabrika Yedeğini Geri Yükle",
        "msg_restore_body": "backups/factory_backup.bin (0x0008..0x003F) fare EEPROM'una geri yüklensin mi?",
        "msg_restore_ok": "Fabrika yedeği geri yüklendi!",
        "msg_restore_err": "Geri Yükleme Hatası",
        # Aydınlatma sekmesi
        "led_preview_box": "Canlı LED Önizleme",
        "led_fx_box": "Efekt Ayarları",
        "led_mode": "Efekt Modu:",
        "led_brightness": "Parlaklık:",
        "led_speed": "Efekt Hızı:",
        "led_direction": "Akış Yönü:",
        "led_dir_cw": "Saat Yönü (CW)",
        "led_dir_ccw": "Saat Yönü Tersi (CCW)",
        "led_dir_both": "Çift Yönlü",
        "led_symmetry": "Simetrik Akış",
        "led_auto_preview": "Renk seçince anında farede önizle",
        "led_colors_box": "Döngü Renkleri (7 × 4-bit RGB)",
        "led_active": "Aktif",
        "led_palette_lbl": "<b>Hızlı Palet</b> (seçili slota uygular):",
        "led_custom_btn": "Seçili Slot İçin Özel Renk Seç...",
        "led_tip": "Sabit (02) / DPI Nefes (00) modlarında seçilen renk tüm DPI kademelerine yazılır; çok renkli modlarda R1..R7 döngü renkleri kullanılır. Kalıcı kayıt için 'Uygula'ya basın.",
        "led_selected_fmt": "Seçili: R{slot} — {hex} {rgb}",
        "led_pick_title": "Döngü Rengi {n}",
        # DPI sekmesi
        "dpi_hw_box": "Donanım Ayarları — SMX-R47 EEPROM",
        "dpi_col_stage": "<b>Kademe</b>",
        "dpi_col_enabled": "<b>Etkin</b>",
        "dpi_col_active": "<b>Aktif</b>",
        "dpi_col_value": "<b>DPI Değeri (5-bit)</b>",
        "dpi_col_color": "<b>LED Rengi</b>",
        "dpi_stage_fmt": "Kademe {n}",
        "dpi_color_btn": "Renk",
        "dpi_fire": "Ateş (Fire) Gecikmesi (0x001A):",
        "dpi_hw_note": "Orijinal SMX-R47 (Instant A725) donanım olarak sabit 125 Hz yoklama hızında çalışır.",
        "dpi_kde_box": "KDE Plasma Sistem Ayarları — KWin / libinput",
        "dpi_ptr_speed": "İşaretçi Hızı (İvme):",
        "dpi_scroll_factor": "Tekerlek Hızı Çarpanı:",
        "dpi_kde_apply": "KDE Ayarını Uygula",
        "dpi_kde_open": "KDE Fare Ayarlarını Aç",
        "dpi_kde_ok": "İşaretçi ve tekerlek hızı KWin'e uygulandı.",
        "dpi_kde_err": "KDE Hatası",
        "dpi_pick_title": "DPI Kademe {n} Rengi",
        # Tuşlar sekmesi
        "btn_schema_box": "SMX-R47 Etkileşimli Şema",
        "btn_schema_hint": "Düzenlemek istediğin tuşa şema üzerinden tıklayabilirsin.",
        "btn_assign_box": "Tuş İşlevleri (7 Fiziksel Tuş)",
        "btn_left_warn": "⚠ Hiçbir tuşta <b>Sol Tık</b> atalı değil! Uygulamadan önce en az bir tuşu Sol Tık yapman önerilir.",
        "btn_reset_layout": "Varsayılan Tuş Düzeni",
        # Makrolar sekmesi
        "mac_slots_box": "Makro Slotları (Maks. {n})",
        "mac_new": "Yeni",
        "mac_del": "Sil",
        "mac_cap_lbl": "<b>EEPROM Kapasitesi:</b>",
        "mac_write_chk": "Uygularken makroları da EEPROM'a yaz",
        "mac_editor_box": "Makro Düzenleyici",
        "mac_name": "Ad:",
        "mac_repeat_mode": "Tekrar Modu:",
        "mac_rep_once": "Bir kez çalıştır",
        "mac_rep_hold": "Basılı tutulduğunca tekrarla",
        "mac_rep_toggle": "Tekrar basana kadar tekrarla",
        "mac_rep_count": "Belirtilen sayıda tekrarla",
        "mac_repeat_count": "Tekrar Sayısı:",
        "mac_rec_start": "● Kaydet (Record)",
        "mac_rec_stop": "■ Kaydı Durdur",
        "mac_rec_hint": "Kayıt için butona basıp klavyeden tuşlara bas (pencere odaktayken).",
        "mac_rec_active": "KAYDEDİLİYOR... Klavyeden tuşlara bas.",
        "mac_rec_stopped": "Kayıt durduruldu.",
        "mac_col_key": "Tuş / Eylem",
        "mac_col_type": "Tür",
        "mac_col_delay": "Gecikme (ms)",
        "mac_up": "↑ Yukarı",
        "mac_down": "↓ Aşağı",
        "mac_rm_step": "Seçili Adımı Sil",
        "mac_add_step": "Adım Ekle",
        "mac_act_press": "Bas ve Bırak (press)",
        "mac_act_down": "Bas (down)",
        "mac_act_up": "Bırak (up)",
        "mac_select_title": "Makro Seç",
        "mac_select_body": "Önce soldan bir makro oluştur veya seç.",
        "mac_limit_title": "Slot Sınırı",
        "mac_limit_body": "Donanım en fazla {n} makro slotu destekler.",
        "mac_new_title": "Yeni Makro",
        "mac_new_prompt": "Makro adı:",
        # Ayarlar sekmesi
        "set_prof_box": "Profil Yönetimi",
        "set_new_prof": "Yeni Profil",
        "set_del_prof": "Aktif Profili Sil",
        "set_export": "JSON Dışa Aktar",
        "set_import": "JSON İçe Aktar",
        "set_sys_box": "Güvenlik, Yedekleme ve udev",
        "set_udev_ok": "Kurulu (/etc/udev/rules.d/99-smx-r47.rules)",
        "set_udev_opt": "İsteğe bağlı — OpenRGB kuralı zaten /dev/hidraw1 erişimi veriyor; packaging/99-smx-r47.rules dosyası hazırdır.",
        "set_udev_fmt": "<b>udev Kuralı:</b> {status}",
        "set_safety": "<b>Güvenlik Kilidi:</b> AKTİF — 0x0000..0x0007 (Magic/VID/PID) yazma korumalı, yalnızca whitelist'teki Report ID 0x07 komutları kabul edilir.",
        "set_backup_btn": "Cihazdan Salt-Okunur EEPROM Yedeği Al (.bin)",
        "set_restore_btn": "Fabrika Yedeğini Geri Yükle",
        "set_log_box": "Canlı HID Paket Günlüğü",
        "set_log_placeholder": "Gönderilen/alınan Report ID 0x07 paketleri burada listelenir...",
        "set_log_clear": "Günlüğü Temizle",
        "set_new_prof_title": "Yeni Profil",
        "set_new_prof_prompt": "Profil adı:",
        "set_export_title": "Profili Dışa Aktar",
        "set_import_title": "Profili İçe Aktar",
        "set_backup_title": "EEPROM Yedeği Kaydet",
        "set_backup_done": "EEPROM yedeği kaydedildi:\n{path}",
    },
    "en": {
        # Window & top/bottom bars
        "device_label": "Device:",
        "device_searching": "Scanning...",
        "device_disconnected": "Not connected (30fa:1040)",
        "perm_rw": "read/write",
        "perm_ro": "permission required",
        "profile_label": "Profile:",
        "lang_label": "Lang:",
        "dry_run": "Safe Simulation (Dry-Run)",
        "tab_lighting": "Lighting (LED)",
        "tab_dpi": "DPI && Speed",
        "tab_buttons": "Button Mapping",
        "tab_macros": "Macros",
        "tab_settings": "Settings && Log",
        "btn_read_device": "Read Device",
        "btn_read_device_tip": "Reads current settings from mouse EEPROM (read-only)",
        "btn_reset": "Reset Defaults",
        "btn_preview": "Preview Live",
        "btn_preview_long": "Preview on Mouse (No EEPROM Write)",
        "btn_preview_tip": "Sends volatile RAM LED preview packets without writing EEPROM",
        "btn_apply": "Apply (Write EEPROM)",
        "msg_loaded_device": "Loaded current settings from device (read-only).",
        "msg_dry_on": "ON (no packets sent to hardware)",
        "msg_dry_off": "OFF (live hardware)",
        "msg_dry_status": "Safe Simulation: {state}",
        "msg_preview_ok": "Live LED preview sent (no EEPROM write).",
        "msg_preview_err": "Preview Error",
        "msg_read_ok": "Read settings from device EEPROM (read-only).",
        "msg_read_err": "Read Error",
        "msg_left_title": "Missing Left Click",
        "msg_left_body": "No button is mapped to Left Click! Continue anyway?",
        "msg_apply_title": "Apply Changes",
        "msg_apply_body": "Write profile '{name}' to SMX-R47 EEPROM?\n(Header region 0x0000..0x0007 is protected by the safety lock.)",
        "msg_apply_dry": "Simulation complete (Dry-Run).",
        "msg_apply_ok": "Profile applied to device!",
        "msg_apply_err": "Apply Error",
        "msg_reset_ok": "Profile reset to default values.",
        "msg_one_profile": "At least one profile must remain.",
        "msg_exported": "Profile exported: {path}",
        "msg_imported": "Profile imported: {name}",
        "msg_restore_missing_title": "Not Found",
        "msg_restore_missing_body": "Factory backup not found:\n{path}",
        "msg_restore_title": "Restore Factory Backup",
        "msg_restore_body": "Restore backups/factory_backup.bin (0x0008..0x003F) to mouse EEPROM?",
        "msg_restore_ok": "Factory backup restored!",
        "msg_restore_err": "Restore Error",
        # Lighting tab
        "led_preview_box": "Live LED Preview",
        "led_fx_box": "Effect Settings",
        "led_mode": "Effect Mode:",
        "led_brightness": "Brightness:",
        "led_speed": "Effect Speed:",
        "led_direction": "Flow Direction:",
        "led_dir_cw": "Clockwise (CW)",
        "led_dir_ccw": "Counter-Clockwise (CCW)",
        "led_dir_both": "Two-Way",
        "led_symmetry": "Symmetric Flow",
        "led_auto_preview": "Preview color on mouse immediately",
        "led_colors_box": "Cycle Colors (7 × 4-bit RGB)",
        "led_active": "Active",
        "led_palette_lbl": "<b>Quick Palette</b> (applies to selected slot):",
        "led_custom_btn": "Pick Custom Color for Selected Slot...",
        "led_tip": "In Static (02) / DPI Breathing (00) modes, the selected color is written to all DPI stages; multi-color modes use R1..R7 cycle colors. Click 'Apply' to save persistently.",
        "led_selected_fmt": "Selected: R{slot} — {hex} {rgb}",
        "led_pick_title": "Cycle Color {n}",
        # DPI tab
        "dpi_hw_box": "Hardware Settings — SMX-R47 EEPROM",
        "dpi_col_stage": "<b>Stage</b>",
        "dpi_col_enabled": "<b>Enabled</b>",
        "dpi_col_active": "<b>Active</b>",
        "dpi_col_value": "<b>DPI Value (5-bit)</b>",
        "dpi_col_color": "<b>LED Color</b>",
        "dpi_stage_fmt": "Stage {n}",
        "dpi_color_btn": "Color",
        "dpi_fire": "Rapid Fire Delay (0x001A):",
        "dpi_hw_note": "Original SMX-R47 (Instant A725) operates at a fixed 125 Hz polling rate in hardware.",
        "dpi_kde_box": "KDE Plasma System Settings — KWin / libinput",
        "dpi_ptr_speed": "Pointer Speed (Accel):",
        "dpi_scroll_factor": "Wheel Scroll Factor:",
        "dpi_kde_apply": "Apply KDE Settings",
        "dpi_kde_open": "Open KDE Mouse Settings",
        "dpi_kde_ok": "Pointer and scroll speed applied to KWin.",
        "dpi_kde_err": "KDE Error",
        "dpi_pick_title": "DPI Stage {n} Color",
        # Buttons tab
        "btn_schema_box": "SMX-R47 Interactive Layout",
        "btn_schema_hint": "Click a button on the diagram to highlight and configure it.",
        "btn_assign_box": "Button Actions (7 Physical Buttons)",
        "btn_left_warn": "⚠ No button is assigned to <b>Left Click</b>! Assign at least one before applying.",
        "btn_reset_layout": "Default Button Layout",
        # Macros tab
        "mac_slots_box": "Macro Slots (Max {n})",
        "mac_new": "New",
        "mac_del": "Delete",
        "mac_cap_lbl": "<b>EEPROM Capacity:</b>",
        "mac_write_chk": "Write macros to EEPROM when applying",
        "mac_editor_box": "Macro Editor",
        "mac_name": "Name:",
        "mac_repeat_mode": "Repeat Mode:",
        "mac_rep_once": "Run once",
        "mac_rep_hold": "Repeat while held",
        "mac_rep_toggle": "Toggle until pressed again",
        "mac_rep_count": "Repeat N times",
        "mac_repeat_count": "Repeat Count:",
        "mac_rec_start": "● Record",
        "mac_rec_stop": "■ Stop Recording",
        "mac_rec_hint": "Click Record and press keys while the window is focused.",
        "mac_rec_active": "RECORDING... Press keys on your keyboard.",
        "mac_rec_stopped": "Recording stopped.",
        "mac_col_key": "Key / Action",
        "mac_col_type": "Type",
        "mac_col_delay": "Delay (ms)",
        "mac_up": "↑ Up",
        "mac_down": "↓ Down",
        "mac_rm_step": "Delete Selected Step",
        "mac_add_step": "Add Step",
        "mac_act_press": "Press & Release (press)",
        "mac_act_down": "Press (down)",
        "mac_act_up": "Release (up)",
        "mac_select_title": "Select Macro",
        "mac_select_body": "Create or select a macro on the left first.",
        "mac_limit_title": "Slot Limit",
        "mac_limit_body": "Hardware supports at most {n} macro slots.",
        "mac_new_title": "New Macro",
        "mac_new_prompt": "Macro name:",
        # Settings tab
        "set_prof_box": "Profile Management",
        "set_new_prof": "New Profile",
        "set_del_prof": "Delete Active Profile",
        "set_export": "Export JSON",
        "set_import": "Import JSON",
        "set_sys_box": "Safety, Backup & udev",
        "set_udev_ok": "Installed (/etc/udev/rules.d/99-smx-r47.rules)",
        "set_udev_opt": "Optional — packaging/99-smx-r47.rules is ready if you need standalone permissions.",
        "set_udev_fmt": "<b>udev Rule:</b> {status}",
        "set_safety": "<b>Safety Lock:</b> ACTIVE — 0x0000..0x0007 (Magic/VID/PID) is write-protected; only whitelisted Report ID 0x07 opcodes are permitted.",
        "set_backup_btn": "Take Read-Only EEPROM Backup (.bin)",
        "set_restore_btn": "Restore Factory Backup",
        "set_log_box": "Live HID Packet Log",
        "set_log_placeholder": "Sent/received Report ID 0x07 packets appear here...",
        "set_log_clear": "Clear Log",
        "set_new_prof_title": "New Profile",
        "set_new_prof_prompt": "Profile name:",
        "set_export_title": "Export Profile",
        "set_import_title": "Import Profile",
        "set_backup_title": "Save EEPROM Backup",
        "set_backup_done": "EEPROM backup saved:\n{path}",
    },
}


def detect_default_lang() -> str:
    env = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "").lower()
    return "tr" if env.startswith("tr") else "en"


def _load_saved_lang() -> str:
    if os.path.exists(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                lang = str(json.load(f).get("lang", "")).lower()
                if lang in STRINGS:
                    return lang
        except (OSError, ValueError, TypeError):
            pass
    return detect_default_lang()


_CURRENT_LANG: str = _load_saved_lang()


def get_lang() -> str:
    return _CURRENT_LANG


def set_lang(lang: str, persist: bool = True) -> None:
    global _CURRENT_LANG
    norm = lang.lower()
    if norm not in STRINGS:
        norm = "en"
    _CURRENT_LANG = norm
    if persist:
        try:
            os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump({"lang": _CURRENT_LANG}, f, indent=2)
        except OSError:
            pass


def t(key: str, **kwargs) -> str:
    table = STRINGS.get(_CURRENT_LANG, STRINGS["en"])
    text = table.get(key, STRINGS["en"].get(key, key))
    if kwargs:
        return text.format(**kwargs)
    return text
