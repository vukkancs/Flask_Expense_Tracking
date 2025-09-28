import os.path

from sqlalchemy import create_engine, text
from openpyxl import load_workbook, Workbook
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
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
if not os.path.exists('postgres' + ev + '.xlsx'):
    wb_out = Workbook()
else:
    wb_out = load_workbook('postgres' + ev + '.xlsx')
for sheet in sheets:
    ws = wb[sheet]
    if sheet in wb_out.sheetnames:
        ws_out = wb_out[sheet]
        ws_out.delete_rows(1, ws_out.max_row)
    wb_out.create_sheet(sheet)
    ws_out = wb_out[sheet]
    fizetes = 3
    dv = DataValidation(type="list", formula1=f"=categories", allow_blank=True)
    sorok = []

    for row in ws.iter_rows(max_col=4, values_only=True):
        if conv(row[2]) in payments:  # beállitja a fizetési modot
            fizetes = payments[row[2]]
        if row[0] or row[1] or row[2]:
            if row[0] and row[1]:
                shop = find_shop(conv(row[0]), shops)
                if shop:
                    sorok.append([sheets[sheet], shops[shop][0], row[1], fizetes, shops[shop][1], ''])
                elif conv(row[0]) in conv(hint):
                    sorok.append([sheets[sheet], shops[hint[conv(row[0])][0]][0], row[1], fizetes,
                                  categories[hint[conv(row[0])][1]], hint[conv(row[0])][2]])
                else:
                    if row[2] and row[2] not in ['atutalas', 'kp']:
                        sorok.append([sheets[sheet], 1, row[1], fizetes, '', str(row[0]) + " " + str(row[2])])
                    else:
                        sorok.append([sheets[sheet], 1, row[1], fizetes, '', row[0]])
            elif row[1] and isinstance(row[1], int):
                if row[2] and row[2] not in ['atutalas', 'kp']:
                    sorok.append([sheets[sheet], 1, row[1], fizetes, 11, str(row[2])])
                else:
                    sorok.append([sheets[sheet], 1, row[1], fizetes, 11, 'Banki költség'])

    ws_out.append(['date', 'shop_id', 'price', 'payment_id', 'category_id', 'note', 'category_sel'])
    red_fill = PatternFill(start_color="FFF08080", end_color="FFF08080", fill_type="solid")
    for sor in sorok:
        ws_out.append(sor)
        row = ws_out.max_row  # Get the last row number
        cell = ws_out.cell(row=row, column=5)
        cell_list = ws_out.cell(row=row, column=7)
        if cell.value == '':
            cell.value = f'=match(G{row},categories,0)'
            cell.fill = red_fill
            dv.add(cell_list)
            cell_list.fill = red_fill

        ws_out.add_data_validation(dv)
        adjust_column_widths(ws_out)
wb_out.save(filename='postgres' + ev + '.xlsx')
wb_out.close()
wb.close()
