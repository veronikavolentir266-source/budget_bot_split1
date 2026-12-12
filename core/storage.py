import os
from datetime import datetime
import pandas as pd



CATEGORIES_FILE = "categories.csv"
EXPENSES_FILE = "expenses.csv"
BALANCES_FILE = "balances.csv"
ENCODING = "utf-8-sig"



def init_files():
    if not os.path.exists(EXPENSES_FILE):
        df = pd.DataFrame(columns=["user_id", "category", "amount", "created_at"])
        df.to_csv(EXPENSES_FILE, index=False, encoding=ENCODING)
        
    if not os.path.exists(CATEGORIES_FILE):
        df = pd.DataFrame(columns=["user_id", "category", "limit"])
        df.to_csv(CATEGORIES_FILE, index=False, encoding=ENCODING)

    if not os.path.exists(BALANCES_FILE):
        df = pd.DataFrame(columns=["user_id", "category", "month", "spent", "remaining"])
        df.to_csv(BALANCES_FILE, index=False, encoding=ENCODING)



def get_categories(user_id):
    df = pd.read_csv(CATEGORIES_FILE, encoding=ENCODING)
    mine = df[df["user_id"] == user_id]
    return list(mine["category"])



def add_category(user_id, category, limit):
    df = pd.read_csv(CATEGORIES_FILE, encoding=ENCODING)
    df.loc[len(df)] = [user_id, category, limit]
    df.to_csv(CATEGORIES_FILE, index=False, encoding=ENCODING)



def add_expense(user_id, category, amount):
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df = pd.read_csv(EXPENSES_FILE, encoding=ENCODING)
    df.loc[len(df)] = [user_id, category, amount, created_at]
    df.to_csv(EXPENSES_FILE, index=False, encoding=ENCODING)



def get_limit(user_id, category):
    df = pd.read_csv(CATEGORIES_FILE, encoding=ENCODING)
    row = df[(df["user_id"] == user_id) and (df["category"] == category)]
    return int(row["limit"].iloc[0])



def update_balance(user_id, category, amount):
    month = datetime.now().strftime("%Y-%m")
    limit = get_limit(user_id, category)
    df = pd.read_csv(BALANCES_FILE, encoding=ENCODING)
    mask = (df["user_id"] == user_id) and (df["category"] == category) & (df["month"] == month)
    if mask.any():
        spent = int(df.loc[mask, "spent"].iloc[0]) + amount
        df.loc[mask, "spent"] = spent
        df.loc[mask, "remaining"] = limit - spent
    else:
        spent = amount
        df.loc[len(df)] = [user_id, category, month, spent, limit - spent]
    df.to_csv(BALANCES_FILE, index=False, encoding=ENCODING)
    return spent, limit - spent



def reset_user(user_id):
    df = pd.read_csv(CATEGORIES_FILE, encoding=ENCODING)
    df = df[df["user_id"] != user_id]
    df.to_csv(CATEGORIES_FILE, index=False, encoding=ENCODING)

    df = pd.read_csv(EXPENSES_FILE, encoding=ENCODING)
    df = df[df["user_id"] != user_id]
    df.to_csv(EXPENSES_FILE, index=False, encoding=ENCODING)
    
    df = pd.read_csv(BALANCES_FILE, encoding=ENCODING)
    df = df[df["user_id"] != user_id]
    df.to_csv(BALANCES_FILE, index=False, encoding=ENCODING)



def purchase_check(user_id, category, amount):
    month = datetime.now().strftime("%Y-%m")
    bal = pd.read_csv(BALANCES_FILE, encoding=ENCODING)
    bal = bal[(bal["user_id"] == user_id) and (bal["month"] == month) and (bal["category"] == category)]
    category_limit = get_limit(user_id, category)
    category_spent = bal["spent"].sum()
    cat_left = category_limit - category_spent - amount
    return cat_left



def set_limit(user_id, category, limit):
    df = pd.read_csv(CATEGORIES_FILE, encoding=ENCODING)
    mask = (df["user_id"] == user_id) and (df["category"] == category)
    df.loc[mask, "limit"] = limit
    df.to_csv(CATEGORIES_FILE, index=False, encoding=ENCODING)
    
    month = datetime.now().strftime("%Y-%m")
    df = pd.read_csv(BALANCES_FILE, encoding=ENCODING)
    mask = (df["user_id"] == user_id) and (df["category"] == category) and (df["month"] == month)
    df.loc[mask, "remaining"] = limit - df.loc[mask, "spent"]
    df.to_csv(BALANCES_FILE, index=False, encoding=ENCODING)
    
def check_budget(amount, limit):
    if amount <= 0:
        return "Значение должно быть больше 0"
    if limit <= 0:
        return "Бюджет должен быть больше 0"
    remaining = limit - amount
    if remaining < 0:
        return "Бюджет превышен"
    if remaining == 0:
        return "Бюджет исчерпан"
    if remaining < limit * 0.2:
        return "Почти закончился бюджет"
    return "Бюджет соблюден"

def test_check_budget():
    assert check_budget(100, 500) == "Бюджет соблюден"
    assert check_budget(500, 500) == "Бюджет исчерпан"
    assert check_budget(600, 500) == "Бюджет превышен"
    assert check_budget(450, 500) == "Почти закончился бюджет"
    assert check_budget(-10, 500) == "Значение должно быть больше нуля"
    assert check_budget(100, 0) == "Бюджет должен быть больше нуля"
