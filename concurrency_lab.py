"""Small, controlled demonstrations of OS concurrency concepts."""
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from banking import withdraw, get_balance, BankingError

def safe_withdrawal_demo(account_id=1001, amount=15000, workers=2):
    """Run simultaneous withdrawals; synchronization prevents overspending."""
    before = get_balance(account_id)
    outcomes = []
    outcome_lock = threading.Lock()

    def task(number):
        try:
            new_balance = withdraw(account_id, amount)
            result = f"Thread {number}: SUCCESS, remaining balance ₹{new_balance:,.2f}"
        except BankingError as exc:
            result = f"Thread {number}: BLOCKED, {exc}"
        with outcome_lock:
            outcomes.append(result)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(task, i + 1) for i in range(workers)]
        for future in futures:
            future.result()

    after = get_balance(account_id)
    return {
        "before": before,
        "after": after,
        "outcomes": sorted(outcomes),
        "successful": sum("SUCCESS" in item for item in outcomes),
    }

def race_condition_demo():
    """Force a lost update using two threads and a barrier."""
    shared_balance = {"value": 100}
    barrier = threading.Barrier(2)

    def deposit_without_lock():
        old_value = shared_balance["value"]
        barrier.wait()
        shared_balance["value"] = old_value + 10

    threads = [threading.Thread(target=deposit_without_lock) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    return {
        "expected": 120,
        "actual": shared_balance["value"],
        "problem": "Both threads read 100 before either writes. One update is lost.",
    }

def deadlock_risk_demo():
    """Show circular-wait risk safely, using timeouts so the demo cannot hang."""
    lock_a = threading.Lock()
    lock_b = threading.Lock()
    barrier = threading.Barrier(2)
    messages = []

    def worker(name, first, second):
        acquired_first = first.acquire(timeout=2)
        if not acquired_first:
            messages.append(f"{name}: could not acquire first lock")
            return
        try:
            messages.append(f"{name}: acquired first lock")
            barrier.wait(timeout=2)
            got_second = second.acquire(timeout=1)
            if got_second:
                messages.append(f"{name}: acquired second lock")
                second.release()
            else:
                messages.append(f"{name}: timed out waiting for second lock (deadlock risk detected)")
        except threading.BrokenBarrierError:
            messages.append(f"{name}: barrier timeout")
        finally:
            first.release()

    one = threading.Thread(target=worker, args=("Thread A", lock_a, lock_b), daemon=True)
    two = threading.Thread(target=worker, args=("Thread B", lock_b, lock_a), daemon=True)
    one.start()
    two.start()
    one.join(timeout=4)
    two.join(timeout=4)
    return messages
