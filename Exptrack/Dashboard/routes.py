from flask import render_template, request, Blueprint
from Exptrack import db
from Exptrack.forms import DashboardSelectForm
from Exptrack.models import Category, Expense
from sqlalchemy import func, extract, desc
from calendar import monthrange, month_name
from datetime import date
from Exptrack.Utils.utils import create_table_data

dashboard = Blueprint('dashboard', __name__, template_folder='templates')


@dashboard.route("/", methods=['GET', 'POST'])
@dashboard.route("/dashboard", methods=['GET', 'POST'])
def show_dashboard():
    form = DashboardSelectForm()
    categories = [category.category for category in Category.query.order_by(Category.id).all()]

    years = db.session.query(extract('year', Expense.date).label('year')).distinct().order_by(desc('year'))
    years = [str(year[0]) for year in years]
    default_year = years[0]
    form.year.choices = [(year, year) for year in years]

    expense_sum = db.session.query(
        extract('year', Expense.date).label('year'),
        extract('month', Expense.date).label('month'),
        Category.category,
        func.sum(Expense.price).label('total_price')
    ).filter(Expense.category_id == Category.id, Expense.business == False)

    # year filtering
    if request.method == 'POST':
        selected_year = int(form.year.data)
        expense_sum = expense_sum.filter(extract('year', Expense.date) == selected_year)
    else:
        selected_year = int(default_year)
        expense_sum = expense_sum.filter(extract('year', Expense.date) == selected_year)

    expense_sum = (expense_sum
                   .group_by('year', 'month', Category.category)
                   .order_by(desc('year'), 'month', Category.category)
                   .all())

    table_data = create_table_data(expense_sum)

    # --- compute grand total for this year ---
    grand_total = sum(
        sum(expenses.values()) for (year, month), expenses in table_data.items()
    )

    # --- compute divisor for average ---
    today = date.today()
    if selected_year < today.year:
        divisor = 12
    if selected_year == today.year:
        current_month_name = month_name[today.month]  # e.g. 9 -> "September"
        months_in_data = [m for (y, m) in table_data.keys() if y == selected_year]

        if current_month_name in months_in_data:
            # prorate current month
            days_in_month = monthrange(today.year, today.month)[1]
            divisor = (today.month - 1) + today.day / days_in_month
        else:
            divisor = today.month - 1 or 1

    avg_expense = grand_total / divisor if divisor else 0

    return render_template(
        'dashboard.html',
        table_data=table_data,
        categories=categories,
        form=form,
        avg_expense=avg_expense
    )
