#!/usr/bin/env python3
import sys

sys.stderr.write("WHISPER_MENUBAR_STARTED\n")
sys.stderr.flush()

import os
from pathlib import Path


def log(msg):
    try:
        sys.stderr.write(f"{msg}\n")
        sys.stderr.flush()
    except Exception:
        pass
    try:
        with open("/tmp/whisper_menubar.log", "a") as f:
            f.write(f"{msg}\n")
    except Exception:
        pass


log("=== Whisper Menu Bar App Starting ===")

import objc
from AppKit import (
    NSApplication,
    NSStatusBar,
    NSMenu,
    NSMenuItem,
    NSAlert,
    NSApplicationActivationPolicyAccessory,
)
from Foundation import NSObject

log("Imported AppKit")

from service_manager import ServiceManager

log("Imported ServiceManager")

APP_BUNDLE_ID = "com.whisper.webservice.menubar"
LOCK_FILE = Path.home() / ".whisper_menubar.lock"


def check_single_instance():
    log("Checking single instance...")
    if LOCK_FILE.exists():
        try:
            content = LOCK_FILE.read_text().strip()
            if content:
                pid = int(content)
                try:
                    os.kill(pid, 0)
                    log(f"Found existing instance with PID {pid}")
                    return False
                except OSError:
                    pass
        except (ValueError, IOError):
            pass

    try:
        LOCK_FILE.write_text(str(os.getpid()))
        log("Created lock file")
        return True
    except IOError:
        log("Failed to create lock file")
        return True


class AppDelegate(NSObject):
    status_item = None
    menu = None
    status_menu_item = None
    start_menu_item = None
    stop_menu_item = None
    logs_menu_item = None
    settings_menu_item = None
    quit_menu_item = None
    port_menu_item = None
    model_menu_item = None
    engine_menu_item = None
    service_manager = None

    @objc.python_method
    def init(self):
        self = objc.super(AppDelegate, self).init()
        if self is None:
            return None
        log("AppDelegate.init() called")
        self.service_manager = ServiceManager()
        log(f"ServiceManager created, base_path={self.service_manager.base_path}")
        return self

    def applicationDidFinishLaunching_(self, notification):
        log("applicationDidFinishLaunching_() called")

        log("Clearing old logs...")
        self.service_manager.clear_logs()
        log("Logs cleared")

        self.setup_status_item()
        self.create_menu()
        self.update_menu_state()
        log("Menu setup complete")

        log("Starting Whisper ASR service...")
        result = self.service_manager.start()
        log(f"Service start result: {result}")

        self.update_menu_state()
        log("Update menu state complete")

    def applicationWillTerminate_(self, notification):
        try:
            if LOCK_FILE.exists():
                content = LOCK_FILE.read_text().strip()
                if content and int(content) == os.getpid():
                    LOCK_FILE.unlink()
        except (ValueError, IOError):
            pass

    def setup_status_item(self):
        log("setup_status_item()")
        self.status_item = NSStatusBar.systemStatusBar().statusItemWithLength_(22)
        self.status_item.setTitle_("🎙️")
        self.status_item.setHighlightMode_(True)

    def create_menu(self):
        log("create_menu()")
        self.menu = NSMenu.alloc().init()

        self.status_menu_item = NSMenuItem.alloc().init()
        self.status_menu_item.setTitle_("🔴 Stopped")
        self.status_menu_item.setEnabled_(False)
        self.menu.addItem_(self.status_menu_item)

        self.menu.addItem_(NSMenuItem.separatorItem())

        self.port_menu_item = NSMenuItem.alloc().init()
        self.port_menu_item.setTitle_("Port: 9000")
        self.port_menu_item.setEnabled_(False)
        self.menu.addItem_(self.port_menu_item)

        self.engine_menu_item = NSMenuItem.alloc().init()
        self.engine_menu_item.setTitle_("Engine: mlx_whisper")
        self.engine_menu_item.setEnabled_(False)
        self.menu.addItem_(self.engine_menu_item)

        self.model_menu_item = NSMenuItem.alloc().init()
        self.model_menu_item.setTitle_("Model: medium")
        self.model_menu_item.setEnabled_(False)
        self.menu.addItem_(self.model_menu_item)

        self.menu.addItem_(NSMenuItem.separatorItem())

        self.start_menu_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "▶️ Start Service", "startService:", ""
        )
        self.menu.addItem_(self.start_menu_item)

        self.stop_menu_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "⏹️ Stop Service", "stopService:", ""
        )
        self.stop_menu_item.setEnabled_(False)
        self.menu.addItem_(self.stop_menu_item)

        self.logs_menu_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_("📋 View Logs...", "showLogs:", "")
        self.menu.addItem_(self.logs_menu_item)

        self.menu.addItem_(NSMenuItem.separatorItem())

        self.settings_menu_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            "⚙️ Settings...", "showSettings:", ""
        )
        self.menu.addItem_(self.settings_menu_item)

        self.menu.addItem_(NSMenuItem.separatorItem())

        self.quit_menu_item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_("🚪 Quit", "terminate:", "")
        self.menu.addItem_(self.quit_menu_item)

        self.status_item.setMenu_(self.menu)

    def update_menu_state(self):
        log("update_menu_state()")
        status = self.service_manager.get_status()
        log(f"Service status: {status}")

        if status["running"]:
            self.status_item.setTitle_("🟢")
            self.status_menu_item.setTitle_("🟢 Running")
            self.start_menu_item.setEnabled_(False)
            self.stop_menu_item.setEnabled_(True)
        else:
            self.status_item.setTitle_("🔴")
            self.status_menu_item.setTitle_("🔴 Stopped")
            self.start_menu_item.setEnabled_(True)
            self.stop_menu_item.setEnabled_(False)

        self.port_menu_item.setTitle_(f"📡 Port: {status['port']}")
        self.engine_menu_item.setTitle_(f"⚡ Engine: {status['engine']}")
        self.model_menu_item.setTitle_(f"🧠 Model: {status['model']}")

    def startService_(self, sender):
        log("startService_() called")
        result = self.service_manager.start()
        log(f"Start result: {result}")
        self.update_menu_state()

    def stopService_(self, sender):
        log("stopService_() called")
        self.service_manager.stop()
        self.update_menu_state()

    def showLogs_(self, sender):
        log("showLogs_() called")
        import subprocess

        status = self.service_manager.get_status()
        if self.service_manager.log_file.exists():
            subprocess.run(["open", "-R", str(self.service_manager.log_file)])

    def showSettings_(self, sender):
        log("showSettings_() called")
        config = self.service_manager.get_config()
        content = (
            f"Engine: {config['engine']}\n"
            f"Model: {config['model']}\n"
            f"Language: {config['language']}\n"
            f"Port: {config['port']}\n\n"
            f"Logs directory:\n{self.service_manager.logs_dir}"
        )
        alert = NSAlert.alloc().init()
        alert.setMessageText_("⚙️ Whisper ASR Settings")
        alert.setInformativeText_(content)
        alert.setAlertStyle_(0)
        alert.addButtonWithTitle_("OK")
        alert.runModal()


def main():
    log("main() called")
    if not check_single_instance():
        log("Another instance is running")
        alert = NSAlert.alloc().init()
        alert.setMessageText_("Whisper ASR is already running")
        alert.setInformativeText_("Another instance of the Whisper ASR Menu Bar app is already running.")
        alert.setAlertStyle_(0)
        alert.addButtonWithTitle_("OK")
        alert.runModal()
        sys.exit(0)

    log("Creating NSApplication")
    app = NSApplication.sharedApplication()

    log("Creating AppDelegate")
    delegate = AppDelegate.alloc().init()
    app.setDelegate_(delegate)

    log("Setting activation policy")
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)

    log("Running app")
    app.run()
    log("app.run() returned")


if __name__ == "__main__":
    log(f"__name__ = {__name__}")
    main()
