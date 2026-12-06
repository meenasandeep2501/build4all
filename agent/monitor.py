import time
#if im intrested into waiting for a while then time.sleep(secondes),time.time(){this will give me the current time} kind of fuction will usefull for me 
from watchdog.observers import Observer
#watchdog usage the opreting system native APIs 
from watchdog.events import FileSystemEventHandler

WATCH_FOLDER = "PROTECTED_FILES"

class SecurityHandler(FileSystemEventHandler):
    def on_accessed(self,event):
        if not event.is_directory:
            print(f"[ACCESS]{event.src_path}")

    def on_created(self, event):
        if not event.is_directory:
            print(f"[CREATED] {event.src_path}")

    def on_modified(self, event):
        if not event.is_directory:
            print(f"[MODIFIED] {event.src_path}")

    def on_deleted(self, event):
        if not event.is_directory:
            print(f"[DELETED] {event.src_path}")

def start_monitor():
    import os
    os.makedirs(WATCH_FOLDER,exist_ok=True)

    handler=SecurityHandler()
    observer=Observer()
    #before this we must have to create the files of secure folder via os
    observer.schedule(handler,path=WATCH_FOLDER,recursive=True)
    observer.start()

    print(f"[SENTINEL] watching folder: {WATCH_FOLDER}")
    print("[SENTINEL] press ctl+c to stop\n")

    try: 
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop() #ask the watcher to stop

    observer.join() #looking for the complete stop

if __name__=="__main__":
    start_monitor()