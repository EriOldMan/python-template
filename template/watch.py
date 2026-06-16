import subprocess
import sys
import time

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

WATCH_EXT = ".py"


class RestartHandler(FileSystemEventHandler):
    def __init__(self, start_cb, stop_cb):
        self.start_cb = start_cb
        self.stop_cb = stop_cb
        self.proc = start_cb()
        self.last_restart = 0

    def on_any_event(self, event):
        if event.is_directory:
            return
        if not event.src_path.endswith(WATCH_EXT):
            return

        now = time.time()

        # simple debounce (avoid double triggers)
        if now - self.last_restart < 1:
            return

        self.last_restart = now
        print(f"[watcher] change: {event.src_path}")

        self.stop_cb(self.proc)
        self.proc = self.start_cb()


def start_bot():
    print("[watcher] starting bot...")
    return subprocess.Popen([sys.executable, "-m", "{{ package_name }}.main"])


def stop_bot(proc):
    if proc and proc.poll() is None:
        print("[watcher] stopping bot...")
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


if __name__ == "__main__":
    handler = RestartHandler(start_bot, stop_bot)

    observer = Observer()
    observer.schedule(handler, path=".", recursive=True)
    observer.start()

    print("[watcher] running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        stop_bot(handler.proc)

    observer.join()
