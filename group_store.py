"""Small JSON-backed storage for per-group Saqer settings."""

import json
import logging
import threading
from copy import deepcopy
from pathlib import Path

logger = logging.getLogger("saqer.storage")
DEFAULT_WELCOME = "🦅 أهلاً بك في المجموعة! اقرأ القوانين واستمتع."
JSON_WRITE_LOCK = threading.RLock()

def load_json(file_path: Path, default=None):
    try:
        loaded = json.loads(file_path.read_text(encoding="utf-8"))
        return loaded
    except FileNotFoundError:
        return deepcopy(default if default is not None else {})
    except (OSError, json.JSONDecodeError):
        logger.exception("Could not read %s; using defaults.", file_path.name)
        return deepcopy(default if default is not None else {})

def save_json(file_path: Path, data):
    temporary_path = file_path.with_name(f"{file_path.name}.tmp")
    try:
        with JSON_WRITE_LOCK:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            temporary_path.replace(file_path)
        return True
    except (OSError, TypeError, ValueError):
        logger.exception("Could not save %s.", file_path.name)
        try:
            temporary_path.unlink(missing_ok=True)
        except OSError:
            logger.exception("Could not remove temporary file %s.", temporary_path.name)
        return False

class GroupStore:
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self._lock = threading.RLock()
        self._groups = {}
        self._load()

    def _load(self):
        if not self.file_path.exists():
            return
        try:
            loaded = json.loads(self.file_path.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                raise ValueError("The groups file must contain a JSON object.")
            self._groups = loaded
        except (OSError, json.JSONDecodeError, ValueError):
            logger.exception("Could not read groups.json; using empty group settings.")
            self._groups = {}

    def _save(self):
        temporary_path = self.file_path.with_name(f"{self.file_path.name}.tmp")
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path.write_text(
                json.dumps(self._groups, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            temporary_path.replace(self.file_path)
            return True
        except OSError:
            logger.exception("Could not save groups.json.")
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                logger.exception("Could not remove the temporary groups file.")
            return False

    def _ensure_group(self, group_id):
        key = str(group_id)
        settings = self._groups.setdefault(key, {})
        if not isinstance(settings, dict):
            logger.warning("Resetting malformed settings for group %s.", key)
            settings = {}
            self._groups[key] = settings
        changed = False
        defaults = {
            "welcome_enabled": True,
            "welcome_message": DEFAULT_WELCOME,
            "captcha_enabled": True,
            "captcha_timeout_seconds": 5 * 60,
            "captcha_button_text": "✅ أنا لست بوتاً",
            "links_enabled": True,
            "mandatory_channel": None,
            "rules": "📜 القوانين:\n1. ممنوع السبام\n2. ممنوع الروابط",
            "stats": {
                "messages": 0,
                "links_deleted": 0,
                "warnings": 0,
                "kicks": 0,
                "new_members": 0,
            },
            "warnings": {},
            "pending_captchas": {},
        }
        for name, default in defaults.items():
            if name not in settings:
                settings[name] = deepcopy(default)
                changed = True
        for name in ("warnings", "pending_captchas", "stats"):
            if not isinstance(settings.get(name), dict):
                logger.warning("Resetting malformed %s data for group %s.", name, key)
                settings[name] = deepcopy(defaults[name])
                changed = True
        if changed:
            self._save()
        return settings

    def get_group_settings(self, group_id):
        with self._lock:
            return deepcopy(self._ensure_group(group_id))

    def get_warning_count(self, group_id, user_id):
        with self._lock:
            settings = self._ensure_group(group_id)
            value = settings["warnings"].get(str(user_id), 0)
            try:
                return max(0, int(value))
            except (TypeError, ValueError):
                return 0

    def set_warning_count(self, group_id, user_id, count):
        with self._lock:
            settings = self._ensure_group(group_id)
            warnings = settings["warnings"]
            key = str(user_id)
            if count > 0:
                warnings[key] = int(count)
            else:
                warnings.pop(key, None)
            return self._save()

    def set_group_setting(self, group_id, name, value):
        allowed = {
            "welcome_enabled", "welcome_message", "captcha_enabled",
            "captcha_timeout_seconds", "captcha_button_text",
            "links_enabled", "mandatory_channel", "rules",
        }
        if name not in allowed:
            raise ValueError(f"Unsupported group setting: {name}")
        with self._lock:
            settings = self._ensure_group(group_id)
            old_value = settings.get(name)
            settings[name] = value
            if self._save():
                return True
            settings[name] = old_value
            return False

    def increment_stat(self, group_id, stat_name, amount=1):
        allowed = {"messages", "links_deleted", "warnings", "kicks", "new_members"}
        if stat_name not in allowed:
            raise ValueError(f"Unsupported group statistic: {stat_name}")
        with self._lock:
            settings = self._ensure_group(group_id)
            stats = settings["stats"]
            try:
                old_value = int(stats.get(stat_name, 0))
            except (TypeError, ValueError):
                old_value = 0
            stats[stat_name] = old_value + amount
            return self._save()

    def list_groups(self):
        with self._lock:
            return {
                group_id: deepcopy(settings)
                for group_id, settings in self._groups.items()
                if str(group_id).lstrip("-").isdigit() and isinstance(settings, dict)
            }

    def add_pending_captcha(self, group_id, user_id, expires_at):
        with self._lock:
            settings = self._ensure_group(group_id)
            pending = settings["pending_captchas"]
            key = str(user_id)
            pending[key] = {"expires_at": float(expires_at), "message_id": None}
            return self._save()

    def set_captcha_message_id(self, group_id, user_id, message_id):
        with self._lock:
            settings = self._ensure_group(group_id)
            pending = settings["pending_captchas"]
            key = str(user_id)
            record = pending.get(key)
            if not isinstance(record, dict):
                return False
            record["message_id"] = int(message_id)
            return self._save()

    def get_pending_captcha(self, group_id, user_id):
        with self._lock:
            settings = self._ensure_group(group_id)
            record = settings["pending_captchas"].get(str(user_id))
            return deepcopy(record) if isinstance(record, dict) else None

    def remove_pending_captcha(self, group_id, user_id):
        with self._lock:
            settings = self._ensure_group(group_id)
            pending = settings["pending_captchas"]
            key = str(user_id)
            record = pending.pop(key, None)
            if record is None:
                return True
            return self._save()

    def list_pending_captchas(self):
        with self._lock:
            records = []
            for group_id, settings in self._groups.items():
                if not isinstance(settings, dict):
                    continue
                pending = settings.get("pending_captchas", {})
                if not isinstance(pending, dict):
                    continue
                for user_id, record in pending.items():
                    if not isinstance(record, dict):
                        continue
                    try:
                        records.append((
                            int(group_id), int(user_id),
                            float(record["expires_at"]),
                            int(record["message_id"]) if record.get("message_id") is not None else None,
                        ))
                    except (KeyError, TypeError, ValueError):
                        pass
            return records