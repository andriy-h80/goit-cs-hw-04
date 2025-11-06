
import threading
import time
from pathlib import Path


def search_in_file(filepath, keywords):
    """Шукає ключові слова у файлі, повертає {слово: [файли]}."""
    results = {word: [] for word in keywords}
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read().lower()
            for word in keywords:
                if word.lower() in text:
                    results[word].append(filepath)
    except Exception as e:
        print(f"Помилка при читанні {filepath}: {e}")
    return results


def threaded_search(filepaths, keywords):
    if not filepaths:
        print("Немає файлів для обробки!")
        return {word: [] for word in keywords}

    start = time.time()
    results = {word: [] for word in keywords}
    threads = []

    def worker(paths):
        for path in paths:
            file_results = search_in_file(path, keywords)
            
            with lock:
                for word, files in file_results.items():
                    results[word].extend(files)

    lock = threading.Lock()
    n_threads = min(4, len(filepaths)) 
    chunk_size = len(filepaths) // n_threads or 1

    for i in range(n_threads):
        chunk = filepaths[i*chunk_size:(i+1)*chunk_size]
        t = threading.Thread(target=worker, args=(chunk,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"Threading час виконання: {time.time() - start:.2f} сек")
    return results


if __name__ == "__main__":
    folder = Path("texts")
    files = [str(p) for p in folder.glob("*.txt")]
    keywords = ["python", "multithreading", "process", "queue"]

    print("\n=== THREADING ===")
    thread_results = threaded_search(files, keywords)

    print("\nРезультати пошуку:")
    for word in keywords:
        print(f"{word}: {set(thread_results[word])}")
