import os.path
from sqlalchemy import create_engine, text
from openpyxl import load_workbook, Workbook
import unicodedata


def conv(input_str):
    if input_str and isinstance(input_str, str):
        normalized_str = unicodedata.normalize('NFD', input_str)
        # Build translation table to remove diacritical marks
        translation_table = str.maketrans('áéíóöőúüűÁÉÍÓÖŐÚÜŰ',
                                          'aeiooouuuAEIOOOUUU')
        # Translate the normalized string using the translation table
        translated_str = normalized_str.translate(translation_table)
        # Remove the remaining diacritical marks
        cleaned_str = ''.join(c for c in translated_str if not unicodedata.combining(c)).lower()
        return cleaned_str
    return input_str


def adjust_column_widths(worksheet):
    for column in worksheet.columns:
        max_length = 0
        column = list(column)
        column_letter = column[0].column_letter  # Get the column letter
        for cell in column:
            try:
                cell_length = len(str(cell.value))
                if cell_length > max_length:
                    max_length = cell_length
            except:
                pass
        adjusted_width = (max_length + 2)
        worksheet.column_dimensions[column_letter].width = adjusted_width


ev = '2024'  # input('Melyik év adatait importáljuk: ')
ho = '11'
honev = 'nov'
db_url = 'postgresql://postgres:postgres@localhost/flask_exptrack'
db = create_engine(db_url).connect()

shop_db = db.execute(text('SELECT * FROM shop')).fetchall()
shops = {conv(shop[1]): (shop[0], shop[2]) for shop in shop_db}
category_db = db.execute(text('SELECT * FROM category')).fetchall()
categories = {conv(cat[1]): cat[0] for cat in category_db}
payment = db.execute(text('SELECT * FROM payment')).fetchall()
payments = {conv(pay[1]): pay[0] for pay in payment}
subcategory_db = db.execute(text('SELECT * FROM subcategory')).fetchall()
subcategories = {conv(cat[2]): cat[0] for cat in subcategory_db}
businesscat_db = db.execute(text('SELECT * FROM businesscat')).fetchall()
businesscat = {conv(cat[1]): cat[0] for cat in businesscat_db}

# sheets = {ev + 'jul': ev + '-07-01', ev + 'aug': ev + '-08-01', ev + 'szept': ev + '-09-01',
#           ev + 'okt': ev + '-10-01', ev + 'nov': ev + '-11-01', ev + 'dec': ev + '-12-01'}
sheets = {ev + honev: ev + '-' + ho + '-01'}

wb = load_workbook("C:/Users/adurugy/Documents/Koltsegek_2023-tol.xlsx")
if not os.path.exists('postgres' + ev + ho + '.xlsx'):
    wb_out = Workbook()
else:
    wb_out = load_workbook('postgres' + ev + ho + '.xlsx')

for sheet in sheets:
    if sheet in wb.sheetnames:
        ws = wb[sheet]
        if sheet in wb_out.sheetnames:
            ws_out = wb_out[sheet]
            ws_out.delete_rows(1, ws_out.max_row)
        else:
            wb_out.create_sheet(sheet)
            ws_out = wb_out[sheet]

        sorok = []

        for row in ws.iter_rows(min_row=2, max_col=7, values_only=True):
            if row[0] is not None:
                datum = sheets[sheet]
                fizetes = payments[conv(row[0])]
                if row[1] is None:
                    bolt = 1
                else:
                    bolt = shops[conv(row[1])][0]
                osszeg = row[2]
                kategoria = categories[conv(row[3])]
                if row[4] is None:
                    alkategoria = ''
                else:
                    alkategoria = subcategories[conv(row[4])]
                megjegyzes = row[5]
                if row[6] is None:
                    uzletikat = ''
                else:
                    uzletikat = businesscat[conv(row[6])]

                sorok.append([datum, bolt, osszeg, fizetes, kategoria, alkategoria, megjegyzes, uzletikat])

        ws_out.append(['date', 'shop_id', 'price', 'payment_id', 'category_id', 'subcategory_id', 'note', 'businesscat_id'])
        for sor in sorok:
            ws_out.append(sor)
            adjust_column_widths(ws_out)

if 'Sheet' in wb_out.sheetnames:
    wb_out.remove(wb_out['Sheet'])
wb_out.save(filename='postgres' + ev + ho + '.xlsx')
wb_out.close()
wb.close()
