from flask import render_template, url_for, redirect, request, Blueprint, flash
from Exptrack import db
from Exptrack.forms import ExcelOpenForm
from Exptrack.models import Expense
from openpyxl import load_workbook

import_data = Blueprint('import_data', __name__, template_folder='templates')


@import_data.route("/import_data", methods=['GET', 'POST'])
def import_expenses():
    form = ExcelOpenForm()
    if request.method == 'POST':
        wb = load_workbook(form.excel.data, data_only=True)
        for sheet in wb.sheetnames:
            if sheet != 'Categories':
                ws = wb[sheet]
                for row in ws.iter_rows(max_col=7, min_row=2, values_only=True):
                    new_expense = Expense(shop_id=row[1], category_id=row[4], subcategory_id=row[5], price=row[2],
                                          payment_id=row[3], note=row[6], date=row[0], business=False)
                    db.session.add(new_expense)
                db.session.commit()
        flash(f'{wb} fájl beimportálva', 'success')
        return redirect(url_for('import_data.import_expenses'))
    return render_template('import_data.html', form=form)
