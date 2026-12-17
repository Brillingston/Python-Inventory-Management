import csv
import math
import logging
import os
import sys
from pathlib import Path
from datetime import datetime

# Docker volume / local data directory
DATA_DIR = Path(os.getenv("DATA_DIR", "."))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Save application output
sys.stdout = open(DATA_DIR / "inventory_output.txt", "w", encoding="utf-8")

# Configure logging
logging.basicConfig(
    filename=str(DATA_DIR / "inventory.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class inventory:

    def __init__(self, transaction_file, stock_file):
        self.transaction_file = transaction_file
        self.stock_file = stock_file
        self.transactions = []
        self.valid_transactions = []
        self.duplicates = []
        self.stock_detail = {}
        self.missing_trans = []
        self.unusual_trans = []
        logging.info("Inventory object initialized")


    #1
    def readfile(self):
        logging.info("Starting to read transaction file")

        try:
            with open(self.transaction_file, "r") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    self.transactions.append(row)

            print("transaction datas accessed succesfully")
            logging.info("Transaction data accessed successfully")
            return True

        except FileNotFoundError:
            print("file cannot be accessed")
            logging.error("Transaction file cannot be accessed")
            return False


    #2
    def read_stock_info(self):
        logging.info("Starting to read stock details")

        try:
            with open(self.stock_file, "r") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    item = row["item"].strip()
                    opening = float(row["opening_stock"].strip())
                    physical = float(row["physical_stock"].strip())

                    self.stock_detail[item] = {
                        "opening": opening,
                        "physical": physical
                    }

            print("stock details extracted from csv succesfully")
            logging.info("Stock details extracted from CSV successfully")
            return True

        except FileNotFoundError:
            print("file cannot be accessed")
            logging.error("Stock details file cannot be accessed")
            return False


    def validate_data(self):
        logging.info("Transaction validation started")

        seen_ids = []

        for t in self.transactions:

            transaction_id = t["id"].strip()
            item = t["item"].strip()
            transaction_type = t["type"].strip()
            quantity = float(t["quantity"].strip())
            employee_id = t["employee_id"].strip()

            duplicate_found = False

            for id in seen_ids:
                if transaction_id == id:
                    duplicate_found = True
                    break

            if duplicate_found:
                self.duplicates.append(transaction_id)

                logging.warning(
                    f"Duplicate transaction detected: {transaction_id}"
                )
                continue
            
            seen_ids.append(transaction_id)

            t["id"] = transaction_id
            t["item"] = item
            t["type"] = transaction_type
            t["employee_id"] = employee_id
            t["quantity"] = quantity

            self.valid_transactions.append(t)

        print("The non validated duplicate datas are: ", self.duplicates)

        logging.info("Transaction validation completed")
        logging.info(
            f"Total valid transactions: {len(self.valid_transactions)}"
        )
        logging.info(
            f"Total duplicate transactions: {len(self.duplicates)}"
        )


    def calculate_stock(self):
        logging.info("Stock calculation started")

        stock_summary = {}

        for item, detail in self.stock_detail.items():

            incoming = 0
            outgoing = 0

            for t in self.valid_transactions:

                if t["item"] == item:

                    if t["type"] == "purchased":
                        incoming += t["quantity"]

                    elif t["type"] in ["dispatched", "wasted"]:
                        outgoing += t["quantity"]

            expected = detail["opening"] + incoming - outgoing

            physical = detail["physical"]

            stock_summary[item] = {
                "opening": detail["opening"],
                "incoming": incoming,
                "outgoing": outgoing,
                "expected": expected,
                "physical": physical,
                "difference": expected - physical
            }

            logging.info(f"Stock calculated for item: {item}")
            logging.info(
                f"Expected stock: {expected}, Physical stock: {physical}"
            )

        print("\nSTOCK SUMMARY DASHBOARD")

        for item, s in stock_summary.items():

            print("\nItem:", item)
            print("Opening stock:", s["opening"])
            print("Incoming stock:", s["incoming"])
            print("Outgoing stock:", s["outgoing"])
            print("Expected stock:", s["expected"])
            print("Physical stock:", s["physical"])

        logging.info("Stock calculation completed")

        return stock_summary

    def export_stock_snapshot(self, stock_summary):
        with open(DATA_DIR / "stock_snapshot.csv", "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "Item",
                "Opening Stock",
                "Incoming",
                "Outgoing",
                "Expected Stock",
                "Physical Stock",
                "Difference"
            ])

            for item, data in stock_summary.items():
                writer.writerow([
                    item,
                    data["opening"],
                    data["incoming"],
                    data["outgoing"],
                    data["expected"],
                    data["physical"],
                    data["difference"]
                ])

        print("Stock snapshot exported successfully.")
        logging.info("Stock snapshot exported successfully")

    def mismatch_check(self, stock_summary):
        logging.info("Stock mismatch checking started")

        print("\n CHECK FOR STOCK MISMATCH ")

        for item, s in stock_summary.items():

            difference = s["difference"]

            print("\nItem:", item)

            if difference > 0:

                print("Physical stock is LESS than expected.")
                print("The discrepancy is:", difference)

                logging.warning(
                    f"Stock shortage detected for {item}. Difference: {difference}"
                )

                print("Possible reasons:")
                print("- Unrecorded wastage")
                print("- Missing dispatch")
                print("- Possible stock loss")

            elif difference < 0:

                print("Physical stock is MORE than expected.")
                print("Extra quantity:", abs(difference))

                logging.warning(
                    f"Extra stock detected for {item}. Difference: {abs(difference)}"
                )

                print("Possible reasons:")
                print("- Missing purchase entry")
                print("- Incorrect physical stock count")

            else:

                print("there is no mismatch . ITS PERFECTLY FINE!")

                logging.info(
                    f"Stock matched successfully for {item}"
                )

        logging.info("Stock mismatch checking completed")


    def check_missing_transactions(self):
        logging.info("Missing transaction checking started")

        numbers = []

        for t in self.valid_transactions:
            numbers.append(int(t["id"][2:]))

        if numbers:

            existing = set(numbers)

            for number in range(min(numbers), max(numbers) + 1):

                if number not in existing:

                    missing_id = "tp" + str(number).zfill(3)

                    self.missing_trans.append(missing_id)

                    logging.warning(
                        f"Missing transaction detected: {missing_id}"
                    )

        print("\n MISSING TRANSACTIONS ")

        if self.missing_trans:
            print("Missing IDs:", self.missing_trans)

        else:
            print("No missing transactions found.")
            logging.info("No missing transactions found")

        logging.info("Missing transaction checking completed")


    def detect_unusual_consumption(self):
        logging.info("Unusual consumption detection started")

        self.unusual_trans = []
        item_consumption = {}

        for t in self.valid_transactions:

            if t["type"] in ["dispatched", "wasted"]:

                item = t["item"]
                quantity = t["quantity"]

                if item not in item_consumption:
                    item_consumption[item] = []

                item_consumption[item].append(quantity)

        print("\n========== UNUSUAL CONSUMPTION ==========")

        for item, quantities in item_consumption.items():

            if len(quantities) < 3:
                print(f"\n{item}: Not enough data for analysis")
                continue

            mean = sum(quantities) / len(quantities)

            variance = sum(
                (q - mean) ** 2 for q in quantities
            ) / len(quantities)

            standard_deviation = math.sqrt(variance)

            print("\nItem:", item)
            print("Mean consumption:", round(mean, 2))
            print("Standard deviation:", round(standard_deviation, 2))

            if standard_deviation == 0:
                print("All consumption quantities are equal.")
                continue

            for t in self.valid_transactions:

                if (
                    t["item"] == item
                    and t["type"] in ["dispatched", "wasted"]
                ):

                    quantity = t["quantity"]

                    z_score = (
                        quantity - mean
                    ) / standard_deviation

                    if z_score > 2:

                        self.unusual_trans.append(t)

                        print("\nUnusual consumption detected!")
                        print("Transaction ID:", t["id"])
                        print("Item:", item)
                        print("Quantity:", quantity)
                        print("Z-score:", round(z_score, 2))

                        logging.warning(
                            f"Unusual consumption detected: "
                            f"Transaction {t['id']}, "
                            f"Item {item}, "
                            f"Quantity {quantity}, "
                            f"Z-score {round(z_score, 2)}"
                        )

        if not self.unusual_trans:

            print("\nNo unusual consumption found.")
            logging.info("No unusual consumption found")

        logging.info("Unusual consumption detection completed")


    def employee_consumption_analysis(self):
        logging.info("Employee consumption analysis started")

        employee_data = {}

        for t in self.valid_transactions:

            employee = t["employee_id"]

            if employee not in employee_data:

                employee_data[employee] = {
                    "wasted": 0,
                    "dispatched": 0
                }

            if t["type"] == "wasted":
                employee_data[employee]["wasted"] += t["quantity"]

            elif t["type"] == "dispatched":
                employee_data[employee]["dispatched"] += t["quantity"]

        print("\n========== EMPLOYEE ANALYSIS ==========")

        for employee, data in employee_data.items():

            print("Employee ID is :", employee)
            print("Total wasted:", data["wasted"])
            print("Total dispatched:", data["dispatched"])

            logging.info(
                f"Employee {employee}: Wasted = {data['wasted']}, "
                f"Dispatched = {data['dispatched']}"
            )

        if employee_data:

            highest = max(
                employee_data,
                key=lambda x: employee_data[x]["wasted"]
            )

            print("\nHighest recorded wastage:")
            print("Employee:", highest)
            print("Quantity:", employee_data[highest]["wasted"])

            logging.warning(
                f"Highest recorded wastage by employee {highest}: "
                f"{employee_data[highest]['wasted']}"
            )

        logging.info("Employee consumption analysis completed")


    def stock_depletion_analysis(self, stock_summary):
        logging.info("Stock depletion analysis started")

        print("\n========== STOCK DEPLETION ANALYSIS ==========")

        for item, s in stock_summary.items():

            item_date = [
                datetime.strptime(t["date"], "%Y-%m-%d").date()
                for t in self.valid_transactions
                if t["item"] == item
            ]

            print("\nItem:", item)

            if not item_date:

                print("No transactions available.")
                logging.info(f"No transactions available for {item}")
                continue

            start_date = min(item_date)
            end_date = max(item_date)

            total_days = (end_date - start_date).days + 1

            print("Start date:", start_date)
            print("End date:", end_date)
            print("Total days:", total_days)

            consumption = s["outgoing"]

            if consumption == 0:

                print("No consumption recorded.")
                logging.info(f"No consumption recorded for {item}")
                continue

            average_daily = consumption / total_days

            current_stock = s["physical"]

            days_remaining = current_stock / average_daily

            print("Current physical stock:", current_stock)
            print("Average daily consumption:", round(average_daily, 2))
            print("Estimated days remaining:", round(days_remaining, 2))

            if days_remaining <= 2:

                print("Status: CRITICAL - Replenishment required soon.")

                logging.critical(
                    f"Critical stock depletion for {item}. "
                    f"Days remaining: {round(days_remaining, 2)}"
                )

            elif days_remaining <= 5:

                print("Status: WARNING - Monitor stock.")

                logging.warning(
                    f"Low stock warning for {item}. "
                    f"Days remaining: {round(days_remaining, 2)}"
                )

            else:

                print("Status: NORMAL")

                logging.info(
                    f"Normal stock level for {item}. "
                    f"Days remaining: {round(days_remaining, 2)}"
                )

        logging.info("Stock depletion analysis completed")


    def generate_report(self, stock_summary):
        logging.info("Final inventory report generation started")

        print("\n========== FINAL STOCK REPORT - VALIDATION & AUDIT ==========")

        for item, s in stock_summary.items():

            print("\nItem:", item)

            if s["difference"] != 0:

                print("Status: MISMATCH")
                print("Discrepancy is:", abs(s["difference"]))

                logging.warning(
                    f"Final report: Stock mismatch for {item}. "
                    f"Discrepancy: {abs(s['difference'])}"
                )

            else:

                print("Status: MATCHED")

                logging.info(
                    f"Final report: Stock matched for {item}"
                )

        print("\nDuplicate transactions:", self.duplicates)
        print("Missing transactions:", self.missing_trans)
        print("Unusual transactions:", len(self.unusual_trans))

        logging.info(
            f"Total duplicate transactions: {len(self.duplicates)}"
        )
        logging.info(
            f"Total missing transactions: {len(self.missing_trans)}"
        )
        logging.info(
            f"Total unusual transactions: {len(self.unusual_trans)}"
        )

        print("\nInventory checking completed")

        logging.info("Final inventory report generated successfully")




    def export_final_report(self, stock_summary):
        import csv

        with open(DATA_DIR / "final_inventory_report.csv", "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "Item",
                "Expected Stock",
                "Physical Stock",
                "Difference",
                "Status"
            ])

            for item, details in stock_summary.items():
                expected = details["expected"]
                physical = details["physical"]
                difference = details["difference"]

                status = "Matched" if difference == 0 else "Mismatch"

                writer.writerow([
                    item,
                    expected,
                    physical,
                    difference,
                    status
                ])




transactions_file = os.getenv(
    "TRANSACTIONS_FILE",
    str(DATA_DIR / "transactions.csv")
)

stock_file = os.getenv(
    "STOCK_FILE",
    str(DATA_DIR / "stock_details.csv")
)

invent = inventory(transactions_file, stock_file)


logging.info("Inventory checking process started")
if invent.readfile() and invent.read_stock_info():

    invent.validate_data()
    stock_summary = invent.calculate_stock()
    invent.export_stock_snapshot(stock_summary)
    invent.mismatch_check(stock_summary)
    invent.check_missing_transactions()
    invent.detect_unusual_consumption()
    invent.employee_consumption_analysis()
    invent.stock_depletion_analysis(stock_summary)
    invent.generate_report(stock_summary)
    invent.export_final_report(stock_summary)
    logging.info("Inventory checking process completed successfully")
else:
    logging.critical(
        "Inventory checking process stopped because required files could not be accessed"
    )