# BankEase

A Python desktop banking application for the CSC304A Operating Systems assignment.

## Visible application features

- Black-and-gold banking dashboard
- Customer account list and combined account balance
- Deposit and withdrawal
- Fund transfer between customer accounts
- Balance enquiry
- Transaction history stored in SQLite

## Operating Systems concepts in the implementation

The customer-facing GUI does not display an OS experiment panel. The OS concepts remain implemented in the Python source code:

- **Multithreading:** `concurrency_lab.py` uses `threading.Thread` and `ThreadPoolExecutor`.
- **Mutual exclusion / synchronization:** `banking.py` protects shared banking operations with `threading.RLock`.
- **Critical sections:** database reads and writes are protected by the shared lock.
- **Race-condition demonstration:** `race_condition_demo()` uses two threads and a barrier to demonstrate a lost update.
- **Deadlock-risk demonstration:** `deadlock_risk_demo()` acquires locks in opposite orders and uses timeouts to avoid hanging.
- **Database consistency:** SQL transactions and conditional balance updates prevent overdrafts and partial transfers.

The concurrency demonstrations are retained as code for explanation and testing; they are not shown as controls in the banking interface.

## Requirements

- Windows 10/11
- Python 3.10 or newer
- Tkinter (normally included with the standard Windows Python installer)

No third-party packages are required.

## Run in VS Code

1. Extract the `BankEase` folder.
2. Open the extracted `BankEase` folder in VS Code.
3. Select **Terminal > New Terminal**.
4. Run:

   ```bash
   python main.py
   ```

The SQLite database `bankease.db` is created automatically the first time the application runs.

## Sample accounts

| Account ID | Customer | Opening balance |
|---|---|---:|
| 1001 | Anagha | ₹25,000 |
| 1002 | Rahul | ₹30,000 |
| 1003 | Priya | ₹20,000 |

These are fictional demonstration records. Do not enter real banking credentials or use real money.

## Run automated tests

From the project folder:

```bash
python -m unittest discover -s tests -v
```

## Important design note

This is an educational prototype, not a production banking application. A real banking system requires authentication, authorization, encryption, audit controls, secure deployment, and extensive security testing.
