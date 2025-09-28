from flask import Blueprint, render_template, request, redirect, url_for, flash
from Exptrack import db
from Exptrack.models import Expense, Shop, Category, Payment, Subcategory, Businesscat
from Exptrack.forms import SearchExpenseForm, CreateExpenseForm
from sqlalchemy import extract, desc, asc, func
from Exptrack.Utils.utils import create_table_payment, remove_accents

expenses_headers = ['Dátum', 'Bolt', 'Ft', 'Megjegyzés', 'Kategória', 'Alkategória',
                    'Fizetési mód', 'Üzleti', 'Üzleti kategoria', '']
expenses = Blueprint('expenses', __name__, template_folder='templates')


# Cache shops, categories, and payments since they are used frequently and unlikely to change often.
def get_shops_categories_payments_businesscats():
    shops = Shop.query.order_by(Shop.shop_name).all()
    categories = Category.query.order_by(Category.category).all()
    businesscats = Businesscat.query.order_by(Businesscat.businesscat).all()
    payments = Payment.query.all()
    return shops, categories, payments, businesscats


def get_subcategories():
    return {
        category_id: [(sub.id, sub.subcategory) for sub in Subcategory.query.filter_by(category_id=category_id).all()]
        for category_id in {sub.category_id for sub in Subcategory.query.all()}
    }


@expenses.route('/expenses', methods=['GET', 'POST'])
def list_expenses():
    form_search = SearchExpenseForm()
    form_create = CreateExpenseForm()

    shops, categories, payments, businesscats = get_shops_categories_payments_businesscats()
    subcategories = get_subcategories()
    shops_with_cat = [{'id': shop.id, 'shop_name': shop.shop_name, 'def_cat_id': shop.def_cat_id} for shop in shops]

    # Get unique years from existing expenses
    years = db.session.query(extract('year', Expense.date).label('year')).distinct().order_by(desc('year')).all()
    years = [year[0] for year in years]

    # default filter is the current year if no other filter is selected
    default_year = years[0]
    filter_year = [Expense.payment_id == Payment.id, extract('year', Expense.date) == default_year]

    form_search.set_choices(shops, categories, payments, businesscats, years)
    form_create.set_choices(shops, categories, payments, businesscats)
    form_search.subcategory_id.choices = [(0, '')] + [(sub.id, sub.subcategory) for sub in Subcategory.query.all()]

    filters = []
    if request.method == 'POST' and form_search.validate():
        if form_search.shop_id.data:
            filters.append(Expense.shop_id == form_search.shop_id.data)
        if form_search.category_id.data:
            filters.append(Expense.category_id == form_search.category_id.data)
        if form_search.subcategory_id.data:
            filters.append(Expense.subcategory_id == form_search.subcategory_id.data)
        if form_search.note.data:
            filters.append(func.unaccent(func.lower(Expense.note)).ilike(f"%{remove_accents(form_search.note.data.lower())}%"))
        if form_search.payment_id.data:
            filters.append(Expense.payment_id == form_search.payment_id.data)
        if isinstance(form_search.price_from.data, int):
            filters.append(Expense.price >= form_search.price_from.data)
        if isinstance(form_search.price_to.data, int):
            filters.append(Expense.price <= form_search.price_to.data)
        if form_search.month.data != '0':
            filters.append(extract('month', Expense.date) == int(form_search.month.data))
        if form_search.businesscat_id.data:
            filters.append(Expense.businesscat_id == form_search.businesscat_id.data)
        filters.append(Expense.business == form_search.business.data)
        filters.append(extract('year', Expense.date) == form_search.year.data)
        filter_year = [Expense.payment_id == Payment.id, extract('year', Expense.date) == form_search.year.data]

        query = Expense.query

        if form_search.sort_column.data == 'shop':
            query = query.join(Shop)
            sort_column = Shop.shop_name
        elif form_search.sort_column.data == 'category':
            query = query.join(Category)
            sort_column = Category.category
        elif form_search.sort_column.data == 'subcategory':
            query = query.join(Subcategory)
            sort_column = Subcategory.subcategory
        elif form_search.sort_column.data == 'payment':
            query = query.join(Payment)
            sort_column = Payment.payment
        else:
            sort_column = getattr(Expense, form_search.sort_column.data)

        if form_search.sort_order.data == 'asc':
            order = asc(sort_column)
        else:
            order = desc(sort_column)
        expenses = query.filter(*filters).order_by(order).all()

    else:
        if request.args:
            # Populate the filters from the URL query parameters (request.args)
            if request.args.get('shop_id') != '0':
                filters.append(Expense.shop_id == int(request.args.get('shop_id')))
                form_search.shop_id.data = int(request.args.get('shop_id'))
            if request.args.get('category_id') != '0':
                filters.append(Expense.category_id == int(request.args.get('category_id')))
                form_search.category_id.data = int(request.args.get('category_id'))
            if request.args.get('subcategory_id'):
                filters.append(Expense.subcategory_id == int(request.args.get('subcategory_id')))
                form_search.subcategory_id.data = int(request.args.get('subcategory_id'))
            if request.args.get('note'):
                filters.append(func.unaccent(func.lower(Expense.note)).ilike(f"%{remove_accents(request.args.get('note').lower())}%"))
                # filters.append(Expense.note.ilike(f"%{request.args.get('note')}%"))
                form_search.note.data = request.args.get('note')
            if request.args.get('payment_id') != '0':
                filters.append(Expense.payment_id == int(request.args.get('payment_id')))
                form_search.payment_id.data = int(request.args.get('payment_id'))
            if request.args.get('business'):
                filters.append(Expense.business == request.args.get('business'))
                form_search.business.data = request.args.get('business') == "true"
            if request.args.get('businesscat_id') != '0':
                filters.append(Expense.businesscat_id == int(request.args.get('businesscat_id')))
                form_search.businesscat_id.data = int(request.args.get('businesscat_id'))
            if request.args.get('price_from'):
                filters.append(Expense.price >= int(request.args.get('price_from')))
                form_search.price_from.data = int(request.args.get('price_from'))
            if request.args.get('price_to'):
                filters.append(Expense.price <= int(request.args.get('price_to')))
                form_search.price_to.data = int(request.args.get('price_to'))
            if request.args.get('month') != '0':
                filters.append(extract('month', Expense.date) == int(request.args.get('month')))
                form_search.month.data = request.args.get('month')
            if request.args.get('year'):
                filters.append(extract('year', Expense.date) == int(request.args.get('year')))
                form_search.year.data = int(request.args.get('year'))
                filter_year = [Expense.payment_id == Payment.id, extract('year', Expense.date) == form_search.year.data]
            query = Expense.query

            if request.args.get('sort_column') == 'shop':
                query = query.join(Shop)
                sort_column = Shop.shop_name
            elif request.args.get('sort_column') == 'category':
                query = query.join(Category)
                sort_column = Category.category
            elif request.args.get('sort_column') == 'subcategory':
                query = query.join(Subcategory)
                sort_column = Subcategory.subcategory
            elif request.args.get('sort_column') == 'payment':
                query = query.join(Payment)
                sort_column = Payment.payment
            else:
                sort_column = getattr(Expense, request.args.get('sort_column'))

            if request.args.get('sort_order') == 'asc':
                order = asc(sort_column)
            else:
                order = desc(sort_column)

            expenses = query.filter(*filters).order_by(order).all()

        else:
            expenses = Expense.query.filter(*filter_year).order_by(desc(Expense.date)).all()

    # Expenses by payment
    expense_by_payment = (db.session.query(
        extract('month', Expense.date).label('month'),
        Payment.payment,
        func.sum(Expense.price).label('total_price'))
        .filter(*filter_year)
        .group_by('month', Payment.payment).order_by('month', Payment.payment)
        .all())

    return render_template('expenses.html', expenses=expenses,
                           expense_by_payment=create_table_payment(expense_by_payment),
                           payments=[payment.payment for payment in Payment.query.all()],
                           headers=expenses_headers,
                           shops=shops_with_cat,
                           subcategories=subcategories,
                           form_search=form_search,
                           form_create=form_create,
                           default_year=default_year)


@expenses.route('/create_expense', methods=['GET', 'POST'])
def create_expense():
    form = CreateExpenseForm()
    shops, categories, payments, businesscats = get_shops_categories_payments_businesscats()
    form.set_choices(shops, categories, payments, businesscats)
    form.subcategory_id.choices = [(sub.id, sub.subcategory) for sub in Subcategory.query.all()]

    if form.validate_on_submit():
        businesscat_id = form.businesscat_id.data
        if businesscat_id == 0:
            businesscat_id = None
        expense = Expense(
            shop_id=form.shop_id.data,
            category_id=form.category_id.data,
            subcategory_id=form.subcategory_id.data,
            price=form.price.data,
            note=form.note.data,
            payment_id=form.payment_id.data,
            date=form.date.data,
            business=form.business.data,
            businesscat_id=businesscat_id
        )
        db.session.add(expense)
        db.session.commit()
        flash('Új költség létrehozva!', 'success')
    else:
        flash(form.errors)
    return redirect(url_for('expenses.list_expenses'))


@expenses.route('/update_expense/<int:expense_id>', methods=['POST'])
def update_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    form = CreateExpenseForm(obj=expense)
    shops, categories, payments, businesscats = get_shops_categories_payments_businesscats()
    form.set_choices(shops, categories, payments, businesscats)
    form.subcategory_id.choices = [(0, '')] + [(sub.id, sub.subcategory) for sub in Subcategory.query.all()]

    if form.validate_on_submit():
        form.populate_obj(expense)
        if form.subcategory_id.data == 0:
            expense.subcategory_id = None
        if form.businesscat_id.data == 0:
            expense.businesscat_id = None
        db.session.commit()
        flash('Költség módosítva!', 'success')

    # Get the presets of the search form
    filters = {'shop_id': request.args.get('shop_id'),
               'category_id': request.args.get('category_id'),
               'subcategory_id': request.args.get('subcategory_id'),
               'year': request.args.get('year'),
               'month': request.args.get('month'),
               'note': request.args.get('note'),
               'payment_id': request.args.get('payment_id'),
               'businesscat_id': request.args.get('businesscat_id'),
               'business': request.args.get('business'),
               'price_from': request.args.get('price_from'),
               'price_to': request.args.get('price_to'),
               'sort_column': request.args.get('sort_column'),
               'sort_order': request.args.get('sort_prder')}

    return redirect(url_for('expenses.list_expenses', **filters))


@expenses.route('/delete_expense/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    db.session.delete(expense)
    db.session.commit()
    flash('Költség törölve!', 'success')
    return redirect(url_for('expenses.list_expenses'))
