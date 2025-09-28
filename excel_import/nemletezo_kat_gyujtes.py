from sqlalchemy import create_engine, text
from openpyxl import load_workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import PatternFill
import unicodedata


def find_shop(string, shops):
    if string in shops:
        return string
    words = string.split()
    for word in words:
        if word in shops:
            return word
    return None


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


ev = '2017'  # input('Melyik év adatait importáljuk: ')

hint = {}
wb_hint = load_workbook("cat_hint.xlsx")
ws_hint = wb_hint.active
for adat in ws_hint.iter_rows(max_col=4, min_row=2, values_only=True):
    hint[conv(adat[0])] = (conv(adat[1]), conv(adat[2]), conv(adat[3]))

db_url = 'postgresql://postgres:postgres@localhost/flask_exptrack'
db = create_engine(db_url).connect()

shop_db = db.execute(text('SELECT * FROM shop')).fetchall()
shops = {conv(shop[1]): (shop[0], shop[2]) for shop in shop_db}
category_db = db.execute(text('SELECT * FROM category')).fetchall()
categories = {conv(cat[1]): cat[0] for cat in category_db}
payment = db.execute(text('SELECT * FROM payment')).fetchall()
payments = {conv(pay[1]): pay[0] for pay in payment}

sheets = {ev + 'jan': ev + '-01-01', ev + 'feb': ev + '-02-01', ev + 'mar': ev + '-03-01', ev + 'apr': ev + '-04-01',
          ev + 'maj': ev + '-05-01', ev + 'jun': ev + '-06-01', ev + 'jul': ev + '-07-01', ev + 'aug': ev + '-08-01',
          ev + 'szept': ev + '-09-01', ev + 'okt': ev + '-10-01', ev + 'nov': ev + '-11-01', ev + 'dec': ev + '-12-01'}

wb = load_workbook("C:/Users/adurugy/Documents/Koltsegek_2017-tol.xlsx")
wb_out = load_workbook('ujcat.xlsx')
ws_out = wb_out['Sheet']

for sheet in sheets:
    ws = wb[sheet]
    dv = DataValidation(type="list", formula1=f"=categories", allow_blank=True)
    ujcat = []
    for row in ws.iter_rows(max_col=4, values_only=True):
        if row[0] and row[1]:
            shop = find_shop(conv(row[0]), shops)
            if not shop and (conv(row[0]) not in hint):
                if row[2] and row[2] not in ['atutalas', 'kp']:
                    ujcat.append([conv(row[0]), '-', '', str(row[0]) + " " + str(row[2])])
                else:
                    ujcat.append([conv(row[0]), '-', '', row[0]])
    red_fill = PatternFill(start_color="FFF08080", end_color="FFF08080", fill_type="solid")
    for sor in ujcat:
        ws_out.append(sor)
        row = ws_out.max_row  # Get the last row number
        cell_list = ws_out.cell(row=row, column=3)
        dv.add(cell_list)
        # cell_list.fill = red_fill
        ws_out.add_data_validation(dv)
        adjust_column_widths(ws_out)
wb_out.save(filename='ujcat.xlsx')
wb_out.close()
wb.close()
