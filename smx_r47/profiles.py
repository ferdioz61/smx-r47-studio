"""SMX-R47 Studio çoklu profil saklama (~/.config/smx-r47-studio/profiles.json)."""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from typing import Dict, List, Tuple

from .protocol import DpiStage, MacroDef, MacroStep, MouseProfile

CONFIG_DIR = os.path.expanduser("~/.config/smx-r47-studio")
PROFILES_PATH = os.path.join(CONFIG_DIR, "profiles.json")


def _default_profiles() -> List[MouseProfile]:
    office = MouseProfile(
        name="Ofis",
        led_mode=2,  # Sabit
        led_brightness=5,
        led_speed=3,
        active_dpi_level=1,
        dpi_stages=[
            DpiStage(True, 3, (0, 15, 15)),   # 800
            DpiStage(True, 5, (0, 0, 15)),    # 1200
            DpiStage(True, 6, (15, 0, 11)),   # 1600
            DpiStage(True, 8, (15, 15, 0)),   # 2400
            DpiStage(False, 9, (15, 0, 0)),   # 3200
            DpiStage(False, 11, (0, 15, 0)),  # 4800
        ],
    )
    game1 = MouseProfile(
        name="Oyun I",
        led_mode=7,  # Ambilight
        led_brightness=7,
        led_speed=5,
        active_dpi_level=2,
        fire_delay_ms=40,
        dpi_stages=[
            DpiStage(True, 3, (0, 15, 15)),
            DpiStage(True, 5, (0, 0, 15)),
            DpiStage(True, 6, (15, 0, 11)),
            DpiStage(True, 8, (15, 15, 0)),
            DpiStage(True, 9, (15, 0, 0)),
            DpiStage(True, 11, (0, 15, 0)),
        ],
        buttons=[0x21, 0x22, 0x23, 0x24, 0x25, 0x06, 0x0E],
    )
    game2 = MouseProfile(
        name="Oyun II",
        led_mode=6,  # Neon
        led_brightness=7,
        led_speed=6,
        active_dpi_level=3,
        fire_delay_ms=30,
        buttons=[0x21, 0x22, 0x23, 0x24, 0x25, 0x06, 0x26],
        macros=[
            MacroDef(
                name="Hızlı Çift Tık",
                repeat_mode="once",
                repeat_count=1,
                steps=[MacroStep("Sol Tık", 25, "press"), MacroStep("Sol Tık", 25, "press")],
            )
        ],
    )
    media = MouseProfile(
        name="Medya",
        led_mode=0,  # Nefes Alma
        led_brightness=4,
        led_speed=2,
        active_dpi_level=1,
        buttons=[0x21, 0x22, 0x23, 0x1B, 0x1A, 0x1F, 0x1E],
    )
    return [office, game1, game2, media]


def profile_to_dict(profile: MouseProfile) -> Dict:
    return asdict(profile)


def profile_from_dict(data: Dict) -> MouseProfile:
    stages = [
        DpiStage(
            enabled=bool(s.get("enabled", True)),
            index=int(s.get("index", 6)),
            color=tuple(int(c) for c in s.get("color", [15, 0, 15])[:3]),  # type: ignore[arg-type]
            rgb8=tuple(int(c) for c in s["rgb8"][:3]) if s.get("rgb8") else None,  # type: ignore[arg-type]
        )
        for s in data.get("dpi_stages", [])
    ]
    macros = [
        MacroDef(
            name=str(m.get("name", "Makro")),
            repeat_mode=str(m.get("repeat_mode", "once")),
            repeat_count=int(m.get("repeat_count", 1)),
            steps=[
                MacroStep(
                    key=str(st.get("key", "Space")),
                    delay_ms=int(st.get("delay_ms", 20)),
                    action=str(st.get("action", "press")),
                )
                for st in m.get("steps", [])
            ],
        )
        for m in data.get("macros", [])
    ]
    user_colors: List[Tuple[int, int, int]] = [
        tuple(int(c) for c in col[:3])  # type: ignore[misc]
        for col in data.get("user_colors", [])
    ]
    defaults = MouseProfile()
    return MouseProfile(
        name=str(data.get("name", "Profil")),
        led_mode=int(data.get("led_mode", defaults.led_mode)),
        led_brightness=int(data.get("led_brightness", defaults.led_brightness)),
        led_speed=int(data.get("led_speed", defaults.led_speed)),
        led_direction=int(data.get("led_direction", defaults.led_direction)),
        led_symmetry=bool(data.get("led_symmetry", defaults.led_symmetry)),
        led_cycle_mask=int(data.get("led_cycle_mask", defaults.led_cycle_mask)),
        user_colors=user_colors if len(user_colors) == 7 else defaults.user_colors,
        active_dpi_level=int(data.get("active_dpi_level", defaults.active_dpi_level)),
        dpi_stages=stages if len(stages) == 6 else defaults.dpi_stages,
        fire_delay_ms=int(data.get("fire_delay_ms", defaults.fire_delay_ms)),
        buttons=[int(b) for b in data.get("buttons", defaults.buttons)][:7],
        macros=macros,
        write_macros=bool(data.get("write_macros", False)),
        _raw_led_hi=int(data.get("_raw_led_hi", defaults._raw_led_hi)),
        _raw_led_b3=int(data.get("_raw_led_b3", defaults._raw_led_b3)),
        _raw_led_b6=int(data.get("_raw_led_b6", defaults._raw_led_b6)),
        _raw_led_mode_hi=int(data.get("_raw_led_mode_hi", defaults._raw_led_mode_hi)),
        _raw_30_tail=[int(x) for x in data.get("_raw_30_tail", defaults._raw_30_tail)][:6],
        _raw_38_head=[int(x) for x in data.get("_raw_38_head", defaults._raw_38_head)][:2],
        _raw_38_mid=[int(x) for x in data.get("_raw_38_mid", defaults._raw_38_mid)][:3],
        _raw_3f_hi=int(data.get("_raw_3f_hi", defaults._raw_3f_hi)),
    )


class ProfileStore:
    def __init__(self, path: str = PROFILES_PATH) -> None:
        self.path = path
        self.profiles: List[MouseProfile] = []
        self.active_name: str = "Ofis"
        self.load()

    def load(self) -> None:
        if not os.path.exists(self.path):
            self.profiles = _default_profiles()
            self.active_name = self.profiles[0].name
            return
        with open(self.path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.profiles = [profile_from_dict(p) for p in raw.get("profiles", [])]
        if not self.profiles:
            self.profiles = _default_profiles()
        self.active_name = str(raw.get("active_name", self.profiles[0].name))

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        payload = {
            "active_name": self.active_name,
            "profiles": [profile_to_dict(p) for p in self.profiles],
        }
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def get(self, name: str) -> MouseProfile:
        for p in self.profiles:
            if p.name == name:
                return p
        return self.profiles[0]

    def upsert(self, profile: MouseProfile) -> None:
        for i, p in enumerate(self.profiles):
            if p.name == profile.name:
                self.profiles[i] = profile
                return
        self.profiles.append(profile)

    def delete(self, name: str) -> bool:
        if len(self.profiles) <= 1:
            return False
        self.profiles = [p for p in self.profiles if p.name != name]
        if self.active_name == name:
            self.active_name = self.profiles[0].name
        return True

    def export_profile(self, profile: MouseProfile, target_path: str) -> None:
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(profile_to_dict(profile), f, ensure_ascii=False, indent=2)

    def import_profile(self, source_path: str) -> MouseProfile:
        with open(source_path, "r", encoding="utf-8") as f:
            prof = profile_from_dict(json.load(f))
        self.upsert(prof)
        return prof
