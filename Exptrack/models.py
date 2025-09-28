from datetime import datetime
from Exptrack import db


class Shop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    shop_name = db.Column(db.String(20), unique=True, nullable=False)
    def_cat_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    exp_shop = db.relationship('Expense', backref='shop', lazy=True)

    def __repr__(self):
        return f"Shop('{self.shop_name}')"


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(20), unique=True, nullable=False)
    exp_cat = db.relationship('Expense', backref='category', lazy=True)
    exp_cat_shop = db.relationship('Shop', backref='category', lazy=True)

    def __repr__(self):
        return f"Category('{self.category}')"


class Subcategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    subcategory = db.Column(db.String(100), nullable=False)
    exp_subcat = db.relationship('Expense', backref='subcategory', lazy=True)
    exp_subcat_cat = db.relationship('Category', backref='subcategory', lazy=True)

    def __repr__(self):
        return f"Subcategory('{self.subcategory}')"


class Businesscat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    businesscat = db.Column(db.String(100), unique=True, nullable=False)
    exp_businesscat = db.relationship('Expense', backref='businesscat', lazy=True)

    def __repr__(self):
        return f"BusinessCategory('{self.businesscat}')"


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    payment = db.Column(db.String(20), unique=True, nullable=False)
    exp_payment = db.relationship('Expense', backref='payment', lazy=True)

    def __repr__(self):
        return f"Payment('{self.payment}')"


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('shop.id'))
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    subcategory_id = db.Column(db.Integer, db.ForeignKey('subcategory.id'))
    businesscat_id = db.Column(db.Integer, db.ForeignKey('businesscat.id'))
    business = db.Column(db.Boolean)
    price = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(100))
    payment_id = db.Column(db.Integer, db.ForeignKey('payment.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return (f"Expense(shop_id={self.shop_id}, category_id={self.category_id}, "
                f"price={self.price}, note='{self.note}', date='{self.date}')")
