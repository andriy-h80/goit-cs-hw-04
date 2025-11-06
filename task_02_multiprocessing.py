
import time
from multiprocessing import Process, Queue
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


def process_worker(paths, keywords, queue):
    partial_results = {word: [] for word in keywords}
    for path in paths:
        file_results = search_in_file(path, keywords)
        for word, files in file_results.items():
            partial_results[word].extend(files)
    queue.put(partial_results)


def multiprocessing_search(filepaths, keywords):
    if not filepaths:
        print("Немає файлів для обробки!")
        return {word: [] for word in keywords}
    
    start = time.time()
    results = {word: [] for word in keywords}
    queue = Queue()

    n_processes = min(4, len(filepaths))
    chunk_size = len(filepaths) // n_processes or 1
    processes = []

    for i in range(n_processes):
        chunk = filepaths[i*chunk_size:(i+1)*chunk_size]
        p = Process(target=process_worker, args=(chunk, keywords, queue))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    while not queue.empty():
        partial = queue.get()
        for word, files in partial.items():
            results[word].extend(files)

    print(f"Multiprocessing час виконання: {time.time() - start:.2f} сек")
    return results


if __name__ == "__main__":
    folder = Path("texts")
    files = [str(p) for p in folder.glob("*.txt")]
    keywords = ["python", "multithreading", "process", "queue"]

    print("\n=== MULTIPROCESSING ===")
    process_results = multiprocessing_search(files, keywords)

    print("\nРезультати пошуку:")
    for word in keywords:
        print(f"{word}: {set(process_results[word])}")
