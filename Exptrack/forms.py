from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, IntegerField, DateField, SelectField, FileField, BooleanField
from wtforms.validators import DataRequired, Optional
from datetime import datetime
import calendar


class SearchExpenseForm(FlaskForm):
    shop_id = SelectField('Bolt', coerce=int, validators=[Optional()])
    category_id = SelectField('Kategória', coerce=int, validators=[Optional()])
    subcategory_id = SelectField('Alkategória', choices=[], coerce=int, validators=[Optional()])
    business = BooleanField('Üzleti költség: ', validators=[Optional()])
    businesscat_id = SelectField('Üzleti kategoria',  coerce=int, validators=[Optional()])
    note = StringField('Megjegyzés', validators=[Optional()])
    payment_id = SelectField('Fizetési Mód', coerce=int, validators=[Optional()])
    date = DateField('Dátum', format='%Y-%m-%d', validators=[Optional()])
    month = SelectField('Hónap', choices=[('0', '')] + [(str(i), month) for i, month
                        in enumerate(calendar.month_name) if month], validators=[Optional()])
    year = SelectField('Év', coerce=int, validators=[Optional()])
    price_from = IntegerField('Ár tól-', validators=[Optional()])
    price_to = IntegerField('Ár ig-', validators=[Optional()])
    submit = SubmitField('Szűrés')
    sort_column = SelectField('Rendezés: ', validators=[Optional()])
    sort_order = SelectField('Sorrend: ', choices=[('desc', 'csökkenő'), ('asc', 'növekvő')], validators=[Optional()])

    def set_choices(self, shops, categories, payments, businesscats, years):
        self.shop_id.choices = [(0, '')] + [(shop.id, shop.shop_name) for shop in shops]
        self.category_id.choices = [(0, '')] + [(category.id, category.category) for category in categories]
        self.payment_id.choices = [(0, '')] + [(payment.id, payment.payment) for payment in payments]
        self.businesscat_id.choices = [(0, '')] + [(businesscat.id, businesscat.businesscat) for businesscat in businesscats]
        self.year.choices = [(year, year) for year in years]
        self.sort_column.choices = [('date', 'Dátum'), ('shop', 'Bolt'), ('price', 'Ár'), ('note', 'Megjegyzés'),
                                    ('category', 'Kategória'), ('subcategory', 'Alkategória'), ('payment', 'Fizetési mód')]


class CreateExpenseForm(FlaskForm):
    shop_id = SelectField('Bolt *', coerce=int, validators=[DataRequired()])
    category_id = SelectField('Kategória *', coerce=int, validators=[DataRequired()])
    subcategory_id = SelectField('Alkategória', choices=[], coerce=int, validators=[Optional()])
    price = IntegerField('Ár *', validators=[DataRequired()])
    note = StringField('Megjegyzés', validators=[Optional()])
    payment_id = SelectField('Fizetési mód *', coerce=int, validators=[DataRequired()])
    date = DateField('Dátum *', default=datetime.now(), format='%Y-%m-%d')
    business = BooleanField('Üzleti költség: ', validators=[Optional()])
    businesscat_id = SelectField('Üzleti kategoria',  coerce=int, validators=[Optional()])
    submit = SubmitField('Létrehoz')

    def set_choices(self, shops, categories, payments, businesscats):
        self.shop_id.choices = [(shop.id, shop.shop_name) for shop in shops]
        self.category_id.choices = [(category.id, category.category) for category in categories]
        self.payment_id.choices = [(payment.id, payment.payment) for payment in payments]
        self.businesscat_id.choices = [(0, '')] + [(businesscat.id, businesscat.businesscat) for businesscat in businesscats]


class TopSelectForm(FlaskForm):
    year = SelectField('Év', coerce=int, validators=[DataRequired()])
    shop = SelectField('Bolt', coerce=int, validators=[DataRequired()])
    month = SelectField('Hónap', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Szűrés')


class DashboardSelectForm(FlaskForm):
    year = SelectField('Év', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Szűrés')


class DimensionCreateForm(FlaskForm):
    shop_name = StringField('Új Bolt')
    category = StringField('Új Kategória')
    payment = StringField('Új Fizetési mód')
    subcategory = StringField('Új Alkategória')
    businesscat = StringField('Üzleti költség')
    def_cat_id = SelectField('Kategória', coerce=int)
    category_id = SelectField('Kategória', coerce=int)
    submit = SubmitField('Létrehoz')


class ExcelOpenForm(FlaskForm):
    excel = FileField('Excel file', )


class LineChartSelectForm(FlaskForm):
    year_interval = SelectField('Year Interval',
                                choices=[(3, 'Last 3 years'), (5, 'Last 5 years'), (10, 'Last 10 years')],
                                default=5,
                                coerce=int)
