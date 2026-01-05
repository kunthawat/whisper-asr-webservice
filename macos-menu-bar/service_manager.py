import os
import sys
import subprocess
import time
import signal
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class ServiceManager:
    DEFAULT_PORT = 9000
    DEFAULT_ENGINE = "mlx_whisper"
    DEFAULT_MODEL = "medium"
    DEFAULT_LANGUAGE = "th"

    def __init__(self, base_path: Optional[str] = None):
        if base_path is None:
            self.base_path = self._detect_base_path()
        else:
            self.base_path = Path(base_path)

        self.logs_dir = self.base_path / "logs"
        self.log_file = self.logs_dir / "webservice.log"
        self.error_log_file = self.logs_dir / "webservice.error.log"
        self.pid_file = self.logs_dir / "service.pid"

        self._process: Optional[subprocess.Popen] = None
        self._starting = False
        self._ensure_logs_dir()

    def _detect_base_path(self) -> Path:
        if getattr(sys, "frozen", False):
            app_path = Path(sys.executable).parent.parent
            return app_path / "Resources"
        elif Path(__file__).parent.parent.exists():
            return Path(__file__).parent.parent
        else:
            return Path.cwd()

    def _ensure_logs_dir(self):
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def get_config(self) -> Dict[str, Any]:
        return {
            "engine": os.environ.get("ASR_ENGINE", self.DEFAULT_ENGINE),
            "model": os.environ.get("ASR_MODEL", self.DEFAULT_MODEL),
            "language": os.environ.get("ASR_DEFAULT_LANGUAGE", self.DEFAULT_LANGUAGE),
            "port": int(os.environ.get("WHISPER_PORT", str(self.DEFAULT_PORT))),
        }

    def is_running(self) -> bool:
        if self._process is not None and self._process.poll() is None:
            return True

        if self.pid_file.exists():
            try:
                pid = int(self.pid_file.read_text().strip())
                try:
                    os.kill(pid, 0)
                    return True
                except OSError:
                    self.pid_file.unlink()
            except (ValueError, IOError):
                pass

        return False

    def get_status(self) -> Dict[str, Any]:
        config = self.get_config()
        running = self.is_running()

        status = {
            "running": running,
            "engine": config["engine"],
            "model": config["model"],
            "language": config["language"],
            "port": config["port"],
        }

        if running:
            status["url"] = f"http://localhost:{config['port']}"
            status["docs_url"] = f"http://localhost:{config['port']}/docs"
        else:
            status["url"] = None
            status["docs_url"] = None

        return status

    def get_port(self) -> int:
        return self.get_config()["port"]

    def _build_command(self) -> list:
        config = self.get_config()

        if getattr(sys, "frozen", False):
            app_path = Path(sys.executable).parent.parent
            resources_path = app_path / "Resources"
            script = resources_path / "app" / "webservice.py"

            if not script.exists():
                script = resources_path / "app" / "app" / "webservice.py"

            cmd = [
                "/Library/Frameworks/Python.framework/Versions/3.10/bin/python3",
                str(script),
                "--host",
                "0.0.0.0",
                "--port",
                str(config["port"]),
            ]
        else:
            python_path = sys.executable
            script = self.base_path / "app" / "webservice.py"
            cmd = [
                python_path,
                str(script),
                "--host",
                "0.0.0.0",
                "--port",
                str(config["port"]),
            ]

        return cmd

    def _build_environment(self) -> Dict[str, str]:
        config = self.get_config()
        env = os.environ.copy()
        env.update(
            {
                "ASR_ENGINE": config["engine"],
                "ASR_MODEL": config["model"],
                "ASR_DEFAULT_LANGUAGE": config["language"],
                "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
            }
        )
        return env

    def start(self) -> bool:
        if self.is_running():
            return True

        if self._starting:
            self._log_to_file("Already starting service, skipping...")
            return True

        self._starting = True

        try:
            cmd = self._build_command()
            env = self._build_environment()

            self._log_to_file(f"Starting service with command: {' '.join(cmd)}")

            env_parts = []
            for k, v in env.items():
                env_parts.append(f'{k}="{v}"')
            env_str = " ".join(env_parts)

            full_cmd = " ".join(f'"{c}"' for c in cmd)

            launch_cmd = f'cd "{self.base_path}" && {env_str} nohup {full_cmd} >> "{self.log_file}" 2>> "{self.error_log_file}" &'

            self._log_to_file(f"Launch command: {launch_cmd}")

            result = os.system(launch_cmd)

            self._log_to_file(f"os.system result: {result}")

            time.sleep(2)

            pid = self._get_service_pid()
            if pid:
                self._log_to_file(f"Found service PID: {pid}")
                self.pid_file.write_text(str(pid))
            else:
                self._log_to_file("Could not find service PID")

            self._starting = False

            time.sleep(10)

            if self.is_running():
                self._log_to_file("Service started successfully")
                return True
            else:
                self._log_to_file("Service failed to start - process not running")
                return False

        except Exception as e:
            self._log_to_file(f"Failed to start service: {e}")
            import traceback

            self._log_to_file(traceback.format_exc())
            self._starting = False
            return False

    def _get_service_pid(self) -> Optional[int]:
        try:
            result = subprocess.run(["pgrep", "-f", "webservice.py"], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                pids = result.stdout.strip().split("\n")
                for pid_str in pids:
                    try:
                        pid = int(pid_str)
                        if pid != os.getpid():
                            self._log_to_file(f"Found webservice.py process with PID: {pid}")
                            return pid
                    except ValueError:
                        pass
            return None
        except Exception as e:
            self._log_to_file(f"Error finding service PID: {e}")
            return None

        except Exception as e:
            self._log_to_file(f"Failed to start service: {e}")
            import traceback

            self._log_to_file(traceback.format_exc())
            self._starting = False
            return False

    def _log_to_file(self, message: str):
        try:
            debug_file = self.base_path / "debug.log"
            with open(debug_file, "a") as f:
                f.write(f"{message}\n")
        except Exception:
            pass

    def stop(self) -> bool:
        if not self.is_running():
            logger.info("Service is not running")
            return True

        try:
            if self._process is not None:
                pid = self._process.pid
                try:
                    if hasattr(os, "killpg"):
                        os.killpg(os.getpgid(pid), signal.SIGTERM)
                    else:
                        os.kill(pid, signal.SIGTERM)
                except OSError:
                    pass
                self._process.wait(timeout=5)

            if self.pid_file.exists():
                try:
                    pid = int(self.pid_file.read_text().strip())
                    try:
                        os.kill(pid, signal.SIGTERM)
                    except OSError:
                        pass
                except (ValueError, IOError):
                    pass
                self.pid_file.unlink()

            self._process = None
            logger.info("Service stopped successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to stop service: {e}")
            return False

    def restart(self) -> bool:
        self.stop()
        time.sleep(1)
        return self.start()

    def get_logs(self, tail_lines: int = 100) -> str:
        if not self.log_file.exists():
            return ""

        try:
            result = subprocess.run(
                ["tail", "-n", str(tail_lines), str(self.log_file)], capture_output=True, text=True, timeout=5
            )
            return result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            try:
                return self.log_file.read_text()[-10000:]
            except IOError:
                return ""

    def get_error_logs(self, tail_lines: int = 50) -> str:
        if not self.error_log_file.exists():
            return ""

        try:
            result = subprocess.run(
                ["tail", "-n", str(tail_lines), str(self.error_log_file)], capture_output=True, text=True, timeout=5
            )
            return result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            try:
                return self.error_log_file.read_text()[-5000:]
            except IOError:
                return ""

    def clear_logs(self) -> bool:
        try:
            if self.log_file.exists():
                self.log_file.write_text("")
            if self.error_log_file.exists():
                self.error_log_file.write_text("")
            if self.pid_file.exists():
                self.pid_file.unlink()
            return True
        except Exception as e:
            logger.error(f"Failed to clear logs: {e}")
            return False
