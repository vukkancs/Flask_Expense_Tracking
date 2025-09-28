from flask import render_template, url_for, flash, redirect, request, Blueprint
from Exptrack import db
from Exptrack.forms import DimensionCreateForm
from Exptrack.models import Shop, Category, Payment, Subcategory, Businesscat
from sqlalchemy import desc


dimensions = Blueprint('dimensions', __name__, template_folder='templates')


@dimensions.route("/dimensions", methods=['GET', 'POST'])
def manage_dimensions():
    form = DimensionCreateForm()
    # shops = Shop.query.order_by(Shop.shop_name).all()
    categories = Category.query.order_by(Category.category).all()
    businesscats = Businesscat.query.order_by(Businesscat.businesscat).all()
    # subcategories = Subcategory.query.order_by(desc(Subcategory.subcategory)).all()
    payments = Payment.query.order_by(Payment.payment).all()
    form.def_cat_id.choices = [(category.id, category.category) for category in categories]
    form.category_id.choices = [(category.id, category.category) for category in categories]

    if request.method == 'POST':
        edit_id = request.form.get('edit_id')
        edit_table = request.form.get('edit_table')
        if edit_id and edit_table:  # Editing existing list element
            if edit_table == 'Shop':
                if request.form['btn'] == 'Módosít':
                    db.session.query(Shop).where(Shop.id == edit_id).update(
                        {"shop_name": form.shop_name.data, "def_cat_id": form.def_cat_id.data})
                    db.session.commit()
                    flash('Kijelölt bolt módosítva!', 'success')
                elif request.form['btn'] == 'Törlés':
                    db.session.query(Shop).where(Shop.id == edit_id).delete()
                    db.session.commit()
                    flash('Kijelölt bolt törölve!', 'success')
            if edit_table == 'Category':
                if request.form['btn'] == 'Módosít':
                    db.session.query(Category).where(Category.id == edit_id).update(
                        {"category": form.category.data})
                    db.session.commit()
                    flash('Kijelölt kategoria módosítva!', 'success')
                elif request.form['btn'] == 'Törlés':
                    db.session.query(Category).where(Category.id == edit_id).delete()
                    db.session.commit()
                    flash('Kijelölt kategoria törölve!', 'success')
            if edit_table == 'Subcategory':
                if request.form['btn'] == 'Módosít':
                    db.session.query(Subcategory).where(Subcategory.id == edit_id).update(
                        {"subcategory": form.subcategory.data, "category_id": form.category_id.data})
                    db.session.commit()
                    flash('Kijelölt alkategória módosítva!', 'success')
                elif request.form['btn'] == 'Törlés':
                    db.session.query(Subcategory).where(Subcategory.id == edit_id).delete()
                    db.session.commit()
                flash('Kijelölt alkategória törölve!', 'success')
            if edit_table == 'Businesscat':
                if request.form['btn'] == 'Módosít':
                    db.session.query(Businesscat).where(Businesscat.id == edit_id).update(
                        {"businesscat": form.businesscat.data})
                    db.session.commit()
                    flash('Kijelölt üzleti kategoria módosítva!', 'success')
                elif request.form['btn'] == 'Törlés':
                    db.session.query(Businesscat).where(Businesscat.id == edit_id).delete()
                    db.session.commit()
                    flash('Kijelölt üzleti kategoria törölve!', 'success')
            if edit_table == 'Payment':
                if request.form['btn'] == 'Módosít':
                    db.session.query(Payment).where(Payment.id == edit_id).update(
                        {"payment": form.payment.data})
                    db.session.commit()
                    flash('Kijelölt fizetési mód módosítva!', 'success')
                elif request.form['btn'] == 'Törlés':
                    db.session.query(Payment).where(Payment.id == edit_id).delete()
                    db.session.commit()
                    flash('Kijelölt fizetési mód törölve!', 'success')
            shops = Shop.query.order_by(Shop.shop_name).all()
            subcategories = Subcategory.query.order_by(desc(Subcategory.subcategory)).all()
            return redirect(url_for('dimensions.manage_dimensions'))
        else:
            if request.form['btn'] == 'Szűrés':
                if form.def_cat_id.data:
                    shops = Shop.query.filter(Shop.def_cat_id == form.def_cat_id.data).order_by(Shop.shop_name).all()
                    subcategories = Subcategory.query.filter(Subcategory.category_id == form.def_cat_id.data).order_by(desc(Subcategory.subcategory)).all()
                if form.category_id.data:
                    shops = Shop.query.filter(Shop.def_cat_id == form.category_id.data).order_by(Shop.shop_name).all()
                    subcategories = Subcategory.query.filter(Subcategory.category_id == form.category_id.data).order_by(desc(Subcategory.subcategory)).all()
                if not form.def_cat_id.data and not form.category_id.data:
                    shops = Shop.query.order_by(Shop.shop_name).all()
                    subcategories = Subcategory.query.order_by(desc(Subcategory.subcategory)).all()
            elif request.form['btn'] == 'Összes':
                shops = Shop.query.order_by(Shop.shop_name).all()
                subcategories = Subcategory.query.order_by(desc(Subcategory.subcategory)).all()
            else:
                if form.shop_name.data and form.def_cat_id.data:
                    db.session.add(Shop(shop_name=form.shop_name.data, def_cat_id=form.def_cat_id.data))
                    flash('Új bolt létrehozva!', 'success')
                if form.category.data:
                    db.session.add(Category(category=form.category.data))
                    flash('Új kategoria létrehozva!', 'success')
                if form.subcategory.data and form.category_id.data:
                    db.session.add(Subcategory(subcategory=form.subcategory.data, category_id=form.category_id.data))
                    flash('Új alkategória létrehozva!', 'success')
                if form.businesscat.data:
                    db.session.add(Businesscat(businesscat=form.businesscat.data))
                    flash('Új üzleti kategoria létrehozva!', 'success')
                if form.payment.data:
                    db.session.add(Payment(payment=form.payment.data))
                    flash('Új fizetési mód létrehozva!', 'success')
                db.session.commit()
                if not any([form.shop_name.data, form.category.data, form.subcategory.data,
                            form.businesscat.data, form.payment.data]):
                    flash('Nem adott meg új lista elemet', 'danger')
                return redirect(url_for('dimensions.manage_dimensions'))
    else:
        shops = Shop.query.order_by(Shop.shop_name).all()
        subcategories = Subcategory.query.order_by(desc(Subcategory.subcategory)).all()

    return render_template('new_dimension.html', title='New Dimension', shops=shops,
                           categories=categories, subcategories=subcategories, businesscats=businesscats,
                           payments=payments, form=form)
