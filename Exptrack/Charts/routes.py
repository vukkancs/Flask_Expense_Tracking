from flask import render_template, request, Blueprint
from Exptrack.forms import TopSelectForm, LineChartSelectForm
from Exptrack import db
import calendar
from datetime import datetime

from Exptrack.models import Category, Expense
from sqlalchemy import func, extract, asc, desc

charts = Blueprint('charts', __name__, template_folder='templates')
charts2 = Blueprint('charts2', __name__, template_folder='templates')


@charts.route('/charts', methods=['GET', 'POST'])
def show_charts():
    form = TopSelectForm()
    line_form = LineChartSelectForm()

    # Set choices for pie and line chart form
    years = db.session.query(extract('year', Expense.date).label('year')).distinct().order_by(desc('year'))
    years = [str(year[0]) for year in years]
    form.year.choices = [(0, 'All')] + [(year, year) for year in years]
    form.month.choices = [(0, 'All')] + [(i, calendar.month_name[i]) for i in range(1, 13)]

    # Filter for pie chart
    expense_query = db.session.query(Expense).filter(Expense.business == False)
    if request.method == 'POST' and 'year' in request.form and 'month' in request.form:
        if form.year.data != 0:
            expense_query = expense_query.filter(extract('year', Expense.date) == int(form.year.data))
        if form.month.data != 0:
            expense_query = expense_query.filter(extract('month', Expense.date) == int(form.month.data))

    category_sum = db.session.query(
        Category.category,
        func.sum(Expense.price).label('total_price')
    ).join(Category, Expense.category_id == Category.id).filter(
        Expense.id.in_(expense_query.with_entities(Expense.id))
    ).group_by(Category.category).order_by(desc('total_price')).all()

    categories = [item.category for item in category_sum]
    total_prices = [item.total_price for item in category_sum]

    # Filter for line chart
    if request.method == 'POST' and 'year_interval' in request.form:
        interval = int(line_form.year_interval.data)
    else:
        interval = 5  # Default to the last 5 years

    current_year = datetime.now().year
    start_year = current_year - interval + 1

    month_sum = db.session.query(
        extract('year', Expense.date).label('year'),
        extract('month', Expense.date).label('month'),
        func.sum(Expense.price).label('total_price')
    ).filter(
        extract('year', Expense.date) >= start_year, Expense.business == False
    ).group_by('year', 'month').order_by('year', 'month').all()

    cumulative_data = {}
    for year, month, total_price in month_sum:
        year = int(year)
        month = int(month)
        if year not in cumulative_data:
            cumulative_data[year] = [0] * 12  # Initialize a list for 12 months

        # Calculate cumulative sum
        cumulative_data[year][month - 1] = total_price + (cumulative_data[year][month - 2] if month > 1 else 0)

    line_data = cumulative_data

    return render_template('charts.html',
                           categories=categories, total_prices=total_prices, form=form, line_form=line_form, line_data=line_data)
