from flask import render_template, request, Blueprint
from Exptrack import db
from Exptrack.forms import TopSelectForm
from Exptrack.models import Shop, Category, Expense
from sqlalchemy import func, extract, desc
import calendar
from Exptrack.Utils.utils import create_table_data_2
from Exptrack.Utils.utils import add_percentage
from datetime import date
from calendar import monthrange, month_name

top = Blueprint('top', __name__, template_folder='templates')


@top.route("/top", methods=['GET', 'POST'])
def show_top():
    form = TopSelectForm()
    years = db.session.query(extract('year', Expense.date).label('year')).distinct().order_by(desc('year'))
    years = [str(year[0]) for year in years]
    form.year.choices = [(0, 'All')] + [(year, year) for year in years]
    form.month.choices = [(0, 'All')] + [(i, calendar.month_name[i]) for i in range(1, 13)]

    # Base query for filtering expenses
    expense_query = db.session.query(Expense).filter(Expense.business == False)

    # Apply filters based on form input
    if request.method == 'POST':
        if form.year.data != 0:
            expense_query = expense_query.filter(extract('year', Expense.date) == int(form.year.data))
        if form.month.data != 0:
            expense_query = expense_query.filter(extract('month', Expense.date) == int(form.month.data))

    # Calculate total expenses for the filtered query
    total_expenses = db.session.query(
        func.sum(Expense.price).label('total_price')
    ).filter(
        Expense.id.in_(expense_query.with_entities(Expense.id))
    ).scalar()

    # Expense sum grouped by category
    category_sum = db.session.query(
        Category.category,
        func.sum(Expense.price).label('total_price')
    ).join(Category, Expense.category_id == Category.id).filter(
        Expense.id.in_(expense_query.with_entities(Expense.id))
    ).group_by(Category.category).order_by(desc('total_price')).all()

    # Shop sum grouped by shop_name
    shop_sum = db.session.query(
        Shop.shop_name,
        func.sum(Expense.price).label('total_price')
    ).join(Shop, Expense.shop_id == Shop.id).filter(
        Expense.id.in_(expense_query.with_entities(Expense.id))
    ).group_by(Shop.shop_name).order_by(desc('total_price')).all()

    # Month sum grouped by year and month
    month_sum = db.session.query(
        extract('year', Expense.date).label('year'),
        extract('month', Expense.date).label('month'),
        func.sum(Expense.price).label('total_price')
    ).filter(
        Expense.id.in_(expense_query.with_entities(Expense.id))
    ).group_by('year', 'month').order_by(desc('total_price')).all()

    # Convert month numbers to month names for display
    month_sum = [{'year': item.year, 'month': calendar.month_name[int(item.month)],
                  'total_price': item.total_price} for item in month_sum]

    category_by_year = db.session.query(
        Category.category,
        extract('year', Expense.date).label('year'),
        func.sum(Expense.price).label('total_price')
        ).join(Category, Expense.category_id == Category.id).filter(
            Expense.id.in_(expense_query.with_entities(Expense.id))
        ).group_by(Category.category, 'year').order_by(Category.category, 'year').all()

    # --- create table_data ---
    table_data = create_table_data_2(category_by_year)

    # --- compute totals per year (same logic you had in template) ---
    year_totals = {}
    for year in years:
        total = 0
        for category, expenses in table_data.items():
            total += expenses.get(year, 0)
        year_totals[int(year)] = total

    # --- compute averages per year ---
    today = date.today()
    year_averages = {}
    for y, total in year_totals.items():
        if y < today.year:
            divisor = 12
        elif y == today.year:
            current_month_name = month_name[today.month]
            # check if current month has data
            months = db.session.query(extract('month', Expense.date)).filter(
                extract('year', Expense.date) == y,
                Expense.business == False
            ).distinct().all()
            months = [m[0] for m in months]

            if today.month in months:
                days_in_month = monthrange(today.year, today.month)[1]
                divisor = (today.month - 1) + today.day / days_in_month
            else:
                divisor = today.month - 1 or 1
        else:
            divisor = 1
        year_averages[y] = total / divisor if divisor else 0

    return render_template(
        'top.html',
        years=years,
        form=form,
        table_data=table_data,
        year_averages=year_averages,
        # keep the other stuff too
        category_sum=add_percentage(category_sum, total_expenses),
        shop_sum=add_percentage(shop_sum, total_expenses),
        month_sum=month_sum,
    )

