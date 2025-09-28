import calendar
import unicodedata


def create_table_data(expense_sum):
    table_data = {}
    for expense in expense_sum:
        year_month = (expense.year, calendar.month_name[int(expense.month)])
        if year_month not in table_data:
            table_data[year_month] = {}
        table_data[year_month][expense.category] = expense.total_price
    return table_data


def create_table_data_2(category_by_year):
    table_data = {}
    for expense in category_by_year:
        if expense.category not in table_data:
            table_data[expense.category] = {}
        table_data[expense.category][str(expense.year)] = expense.total_price
    return table_data


def create_table_payment(expense_by_payment):
    table_data = {}
    for expense in expense_by_payment:
        if calendar.month_name[int(expense.month)] not in table_data:
            table_data[calendar.month_name[int(expense.month)]] = {}
        table_data[calendar.month_name[int(expense.month)]][expense.payment] = expense.total_price
    return table_data


def add_percentage(query_data, grand_total):
    query_pct = []
    for dimension, total_price in query_data:
        percentage = round((total_price / grand_total) * 100 if grand_total else 0, 1)
        query_pct.append({
            'dimension': dimension,
            'total_price': total_price,
            'percentage': percentage})
    return query_pct


def remove_accents(input_str):
    return ''.join(
        c for c in unicodedata.normalize('NFD', input_str)
        if unicodedata.category(c) != 'Mn')
